# Scoring endpoint design

## Goal
Score every transaction at authorization time, in < 200 ms p95, with the same
features the model was trained on.

## Architecture
1. **Event ingestion.** The payments service emits a transaction event to Kafka
   (topic: `transactions.raw`) the moment a card/P2P/wire request arrives.
2. **Feature service.** A stateless service reads the event, joins the
   account-level features (from a Redis cache keyed by `account_id`, refreshed
   nightly from the accounts warehouse), and computes the rolling features
   (`avg_transaction_amount_30d`, `transaction_velocity_1h`) from a rolling
   event store (e.g. a 30-day Kafka window or a ClickHouse table).
3. **Model service.** Loads `scoring_artifact.pkl` once at startup. Exposes
   `POST /v1/score` accepting the engineered feature dict, returning
   `{risk_score, band, top_contributors}`.
4. **Decision.** The payments service combines the score with policy:
   - `>= 0.8` -> soft-block + step-up verification (OTP / device re-bind).
   - `0.5 - 0.8` -> allow but enqueue for analyst review.
   - `< 0.5` -> allow.
5. **Persistence.** Every score + the contributing features are written to the
   `scores` table (see extension path) for audit, monitoring and retraining.

## Non-functional
- p95 latency < 200 ms (model inference is ~5 ms; the rest is feature lookup).
- Availability 99.9% (fraud scoring is on the critical payment path).
- The model service is versioned (`/v1/score`); a new model version ships as
  `/v2/score` and is canary-tested before cut-over.

## Anti-leakage guard
Only features available BEFORE authorization are used. `status` is excluded by
construction (see notebook 03). Rolling features use `.shift(1)` semantics, same
as training.

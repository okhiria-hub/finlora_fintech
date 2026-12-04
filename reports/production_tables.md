# Production tables (extension path)

## 1. `transactions` (event log)
One row per transaction, written at authorization. Adds `score`, `band`,
`decision`, `model_version`, `scored_at`. This is the live input and the audit
trail.

## 2. `labels` (investigations)
One row per reviewed transaction: `transaction_id`, `analyst_id`, `outcome`
(confirmed_fraud / false_positive / escalated / auto_resolved), `evidence`,
`labeled_at`. Seeds retraining; drives precision/recall monitoring.

## 3. `scores` (history)
Append-only: `transaction_id`, `model_version`, `risk_score`, `top_contributors`
(JSON), `scored_at`. Lets us replay any decision, compute drift, and compare
model versions side by side.

## 4. `devices` (future)
One row per device id: first-seen, distinct accounts linked, reputation score,
is_emulator, ip_hash. Enables a device graph feature that should lift recall on
fraud rings (a known limitation today).

## 5. `accounts` (existing, enriched)
Today's accounts table + a nightly refresh of `personal_spend_baseline_usd` and
rolling 30-day aggregates, cached in Redis keyed by `account_id` for the
scoring endpoint.

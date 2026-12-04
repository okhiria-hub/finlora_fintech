# Retraining cadence & triggers

## Cadence
- **Scheduled:** monthly retrain on a rolling 90-day window of confirmed labels.
- **Canary:** each new model is shadow-scored for 7 days against the live model;
  promoted only if its precision and recall on the shadow set are both >= the
  incumbent's.

## Triggers (any one forces an off-cycle retrain)
1. **Score-distribution drift.** Population Stability Index (PSI) of the daily
   score distribution vs. the training distribution exceeds 0.2.
2. **Precision drop.** Rolling 7-day analyst-confirmed precision drops > 20%
   below the training-test precision (0.35).
3. **Recall drop.** Confirmed-fraud rate among un-flagged transactions
   (chargebacks / customer reports) rises > 30% above baseline.
4. **New segment.** A new channel, currency, or merchant category appears that
   was not in training (the one-hot baseline would silently absorb it).
5. **Rule change.** Risk team changes a manual rule; the model is retrained to
   avoid the model and rules diverging.

## Process
Each retraining run is versioned (model vN), its metrics are logged to the
`scores`/`labels` tables, and a model card (dataset, metrics, drift) is filed
before promotion.

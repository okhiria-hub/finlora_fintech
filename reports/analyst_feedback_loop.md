# Analyst feedback loop

## Outcome logging
For every transaction routed to the review queue, the analyst records an outcome:
- `confirmed_fraud`   -> the transaction was fraud (positive label).
- `false_positive`     -> legitimate (negative label).
- `escalated`          -> needs more info (held in pending state).
- `auto_resolved`      -> customer confirmed legitimate via step-up verification.

These outcomes are written to the `labels` table (see extension path), keyed by
`transaction_id`, with the analyst id, timestamp, and evidence notes.

## Closing the loop
1. Daily: confirmed-fraud labels are joined back to the original feature rows.
2. Weekly: precision/recall are recomputed against analyst labels (the
   monitoring dashboard, next section).
3. Monthly: confirmed-fraud rows from the last 30 days are added to the
   training set; rows older than the retraining window are dropped.

## Incentive
The dashboard shows each analyst's "confirm rate" (confirmed / reviewed) so the
team can see whose flags are most accurate, and so labels are not gamed.

# Limitations and risks

1. **Synthetic data.** The dataset is synthetic. Model performance here is NOT a
   guarantee of real-world performance. Patterns learned may not match live fraud.
   The model must be re-validated on real (anonymised) data before production.

2. **Class imbalance.** Fraud is ~2.66%. Even with class weighting, precision is
   moderate (~0.35 at threshold 0.5). Operating at higher recall WILL raise false
   positives. Threshold tuning (notebook 06) is required before go-live.

3. **Overfitting (Random Forest).** Train ROC-AUC (0.98) exceeds test (0.93).
   Depth-10 trees fit training noise. Options if it worsens: reduce max_depth,
   increase min_samples_leaf, or use gradient boosting with early stopping.

4. **No temporal validation.** The split is random stratified, not time-based.
   For a production fraud model, a **time-based split** (train on older data,
   test on newer) is essential to measure true drift. Synthetic timestamps make
   this less meaningful here but the methodology gap must be fixed on real data.

5. **Pre-computed behavioural features.** `avg_transaction_amount_30d` and
   `amount_to_avg_ratio` were supplied pre-computed. We verified they are
   past-only (no leakage), but in production they must be recomputed in real time
   from the rolling event log, with the same definition, or scores will drift.

6. **`status` excluded (leakage guard).** Reversed transactions carry a huge
   fraud signal, but status is only known after authorization. Excluding it is
   correct for real-time scoring but means recall is lower than it could be for
   post-authorization review use-cases.

7. **No device or IP graph.** Device-id and IP reputation are absent. Fraud rings
   often share devices/IPs; a device graph feature would likely lift recall.

8. **Explainability is partial.** Random Forest importances show WHAT matters
   globally but not WHY a single transaction was flagged. For per-transaction
   explanations, add SHAP in a later iteration.

9. **Cold-start accounts.** `has_30d_history` flags accounts with no prior data;
   the ratio is unreliable there and the model relies on other signals. New
   accounts should default to a higher review priority.

10. **No concept-drift monitoring yet.** Fraud patterns evolve; a monitoring plan
    (notebook 08) is required to catch drift in score distribution, precision and
    recall over time.

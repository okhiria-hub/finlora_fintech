# Finlora Fraud Detection & Risk Scoring — Overall Summary

## What we built
A machine-learning risk-scoring pipeline that replaces Finlora's fixed-threshold
rules with a continuous, rankable fraud probability for every transaction.

Pipeline (8 notebooks):
1. Data cleaning & merge -> processed_data/test_cleaned_data.csv
2. Exploratory data analysis (fraud patterns + behavioural signals)
3. Feature engineering (leakage-checked, one-hot encoded, 52 features)
4. Model training (Logistic Regression baseline + Random Forest primary)
5. Feature importance & error analysis
6. Full evaluation & operating points (this notebook)
7. Streamlit dashboard (prioritised, explainable review queue)
8. Monitoring plan & final documentation

## Headline results (test set, threshold 0.5)
- Random Forest: precision 0.3502, recall 0.8198,
  F1 0.4907, ROC-AUC 0.931, alerts/day 3.4.
- Logistic Regression: precision 0.2687, recall 0.8568,
  F1 0.4091, ROC-AUC 0.939.
- Rule-based baseline: precision 0.0482, recall 0.5516,
  F1 0.0887, alerts/day 66.7.

## Against the success criteria
1. **Improved fraud detection (recall):** RF recall ~0.82 vs rule ~0.55 — the
   model catches materially more fraud.
2. **Sustainable false-positive rate (precision):** RF precision ~0.35 vs rule
   ~0.05 — a ~7.3x improvement,
   with 19.6x fewer alerts/day.
3. **Risk prioritisation & efficiency:** scores rank alerts; the 0.8 sub-queue
   isolates highest-confidence flags for immediate action.
4. **Explainability:** top drivers identified (velocity, amount deviation, new
   device, cross-border, account age, high-risk merchant category); a plain-language
   analyst cheat sheet is in eda_reports/what_makes_a_tx_risky.md.
5. **Tunable thresholds:** threshold table + recommendation let the risk team
   dial recall vs precision per segment.
6. **Scalable data foundation:** a clean, reusable CSV + model artefact pipeline
   that future use cases (credit risk, churn, budgeting) can build on.

## Top behavioural drivers (model + EDA agree)
1. transaction_velocity_1h (strongest)
2. amount_to_avg_ratio / log_ratio (amount deviation from the account baseline)
3. is_new_device + is_cross_border (and their combination)
4. account_age_days (young accounts over-index)
5. merchant_category (Gambling/Gaming, Crypto Exchange, Wire Transfer)

## Recommendation
- **Deploy the Random Forest** at threshold **0.5** with a **0.8 high-priority
  sub-queue**. Tune per segment over time.
- Keep the Logistic Regression as an interpretable benchmark and a fallback.
- Add the 4 cheap manual rules from notebook 05 in front of the model for
  instant hard-blocks on obvious cases.

## Limitations to carry forward
- Synthetic data — re-validate on real data before production.
- Random split, not time-based — switch to a temporal split on live data.
- Random Forest overfits slightly (train 0.98 vs test 0.93 AUC).
- `status` excluded as leakage; recall is lower than a post-auth model could be.
- No device/IP graph; add for fraud-ring detection.
- Add SHAP for per-transaction explanations.
- Implement the monitoring plan (notebook 08) before go-live.

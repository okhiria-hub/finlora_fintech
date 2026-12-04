# Finlora Fraud Detection & Risk Scoring

A machine-learning pipeline that replaces Finlora's static, rule-based fraud
flags with a continuous, rankable risk score for every transaction.

## What is here
```
finlora_fintech/
  notebooks/                  8 Jupyter notebooks (run in order 01 -> 08)
  processed_data/
    test_cleaned_data.csv     cleaned, merged dataset (the single source of truth)
    modeling_table.csv        deployment-ready: cleaned + engineered helper columns
    features.csv              model-ready feature matrix X
    target.csv                target y (is_fraud)
    cleaning_log.json         every cleaning decision, auditable
    feature_metadata.json     feature list + engineering decisions
    rule_baseline.json        rule-based baseline metrics
    training_metrics.json     model metrics on train + test
    precision_at_recall.csv   precision at 70/80/90% recall
    threshold_table.csv       alerts/day, precision, recall, FTE per threshold
    model_comparison.csv      rule vs Logistic Regression vs Random Forest
    operating_recommendation.json   recommended thresholds
    segment_performance.csv   per-segment precision/recall/AUC
    top_drivers.csv           top behavioural drivers (RF + LogReg)
    logreg_coefficients.csv   Logistic Regression coefficients
    models/                   pickled RF, LogReg, scaler, scoring artifact
  eda_reports/                all charts + the written summaries (MD)
  streamlit_app/app.py        the deployed dashboard
```

## How to reproduce
1. `pip install pandas numpy scikit-learn matplotlib seaborn nbformat jupyter streamlit`
2. Put `finlora_transactions.csv` and `finlora_accounts.csv` in `raw_data/`.
3. Run the notebooks in order: `01_data_cleaning` -> `08_monitoring_and_final_docs`.
   Each notebook reads from `processed_data/` and writes its outputs back there and into related folders.
4. To launch the dashboard:
   ```
   cd finlora_fintech/streamlit_app
   streamlit run app.py
   ```

## Headline results (test set, threshold 0.5)
- Random Forest: precision ~0.35, recall ~0.82, F1 ~0.49, ROC-AUC ~0.93.
- Logistic Regression: precision ~0.27, recall ~0.86, F1 ~0.41, ROC-AUC ~0.94.
- Rule baseline: precision ~0.05, recall ~0.55, F1 ~0.09.
- The model is ~7x more precise than the rule at higher recall, with ~20x fewer
  alerts per day.

## Key decisions (see the walkthrough document for full rationale)
- `status` is EXCLUDED from features (target leakage: known only after auth).
- `device_id` / `is_new_device` nulls -> "unknown" category + missing flag.
- `merchant_name` nulls -> "unknown" (expected for Payroll / P2P transfers).
- Negative amounts kept; `is_refund` flag added.
- Class imbalance handled with `class_weight='balanced'` / `balanced_subsample`
  (preserves the true distribution; no synthetic data).
- 75/25 stratified split; scaler fit on train only.

## Limitations
The dataset might be SYNTHETIC. Re-validate on real data before production. See
`eda_reports/limitations.md` for the full list.

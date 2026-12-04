# Git / handover checklist

- [ ] Notebooks cleaned, re-run top to bottom, outputs present (01 -> 08).
- [ ] `finlora_fintech/README.md` written.
- [ ] `finlora_fintech/processed_data/` contains all CSVs + JSON logs.
- [ ] `finlora_fintech/processed_data/models/` contains RF, LogReg, scaler, scoring artifact.
- [ ] `finlora_fintech/eda_reports/` contains all charts + MD summaries.
- [ ] `finlora_fintech/streamlit_app/app.py` runs locally (`streamlit run app.py`).
- [ ] `.gitignore` excludes large raw data (`raw_data/*.csv`) and __pycache__.
- [ ] Branch: `feature/fraud-risk-scoring`; PR description links to the walkthrough doc.
- [ ] Model card filed: dataset, metrics, drift triggers, owner.
- [ ] Stakeholder summary shared with risk + leadership.

"""Finlora fraud-detection Streamlit dashboard.

A prioritised, explainable review queue for the risk team.

Run locally:
    cd finlora_fintech/streamlit_app
    streamlit run streamlit_app/app.py


Requires: streamlit, pandas, numpy, scikit-learn (pickle is stdlib).
The model artifact is loaded from model/models/scoring_artifact.pkl and the
cleaned test data from data/processed_data/modeling_table.csv.
"""
import os, pickle
from importlib import import_module

st = import_module("streamlit")
pd = import_module("pandas")
np = import_module("numpy")

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
PROCESSED = os.path.join(PROJECT_ROOT, "data", "processed_data")
MODELS = os.path.join(PROJECT_ROOT, "model", "models")
    

@st.cache_resource
def load_artifact():
    with open(os.path.join(MODELS, "scoring_artifact.pkl"), "rb") as f:
        return pickle.load(f)


@st.cache_data
def load_data():
    # modeling_table.csv has every field score_transaction needs (raw + engineered).
    return pd.read_csv(os.path.join(PROCESSED, "modeling_table.csv"))


def score_transaction(raw, artifact):
    """Score a single raw transaction dict.

    Mirrors notebook 07's scoring function exactly: log transforms, ratio cap,
    one-hot with drop_first, alignment to the training feature order. Missing
    fields default to neutral values; unseen categories map to the dropped
    baseline level. Returns (risk_score, list of (feature, contribution)).
    """
    model = artifact["model"]
    feat_cols = artifact["feature_columns"]
    levels = artifact["categorical_levels"]

    amt = float(raw.get("amount", 0))
    avg = float(raw.get("avg_transaction_amount_30d", 0))
    ratio = float(raw.get("amount_to_avg_ratio", 0))
    base = float(raw.get("personal_spend_baseline_usd", 0))

    row = {
        "amount": amt,
        "amount_to_avg_ratio": ratio,
        "amount_to_avg_ratio_capped": min(ratio, 100),
        "avg_transaction_amount_30d": avg,
        "transaction_velocity_1h": float(raw.get("transaction_velocity_1h", 0)),
        "tx_count_30d_past": float(raw.get("tx_count_30d_past", 0)),
        "log_amount": np.log1p(abs(amt)),
        "log_avg_30d": np.log1p(max(avg, 0)),
        "log_ratio": np.log1p(min(ratio, 100)),
        "log_baseline": np.log1p(max(base, 0)),
        "account_age_days": float(raw.get("account_age_days", 0)),
        "hour_of_day": float(raw.get("hour_of_day", 0)),
        "is_cross_border": int(raw.get("is_cross_border", 0)),
        "is_refund": int(raw.get("is_refund", 0)),
        "device_id_missing": int(raw.get("device_id_missing", 0)),
        "is_new_device_missing": int(raw.get("is_new_device_missing", 0)),
        "has_30d_history": int(raw.get("has_30d_history", 1)),
        "no_avg_history": int(raw.get("no_avg_history", 0)),
    }

    cat_row = {}
    for col, lvl_list in levels.items():
        val = raw.get(col)
        if val not in lvl_list:
            continue
        for lvl in lvl_list[1:]:  # drop_first -> skip the baseline level
            cat_row[col + "_" + str(lvl)] = int(val == lvl)

    X_one = pd.DataFrame([{**row, **cat_row}]).reindex(columns=feat_cols, fill_value=0)
    proba = float(model.predict_proba(X_one)[0, 1])

    importances = model.feature_importances_
    contribs = []
    for col, val in X_one.iloc[0].items():
        if float(val) != 0:
            contribs.append((col, float(importances[list(feat_cols).index(col)]) * float(val)))
    contribs.sort(key=lambda x: abs(x[1]), reverse=True)
    return proba, contribs[:5]


def row_to_raw(r):
    dev = {0: "known", 1: "new", -1: "unknown"}.get(int(r["is_new_device"]), "unknown")
    return {
        "account_type": r["account_type"], "kyc_tier": r["kyc_tier"],
        "channel": r["channel"], "merchant_category": r["merchant_category"],
        "currency": r["currency"], "day_of_week": r["day_of_week"],
        "is_new_device": dev,
        "amount": r["amount"], "avg_transaction_amount_30d": r["avg_transaction_amount_30d"],
        "amount_to_avg_ratio": r["amount_to_avg_ratio"],
        "transaction_velocity_1h": r["transaction_velocity_1h"],
        "account_age_days": r["account_age_days"],
        "personal_spend_baseline_usd": r["personal_spend_baseline_usd"],
        "is_cross_border": r["is_cross_border"], "hour_of_day": r["hour_of_day"],
        "is_refund": r["is_refund"], "device_id_missing": r["device_id_missing"],
        "is_new_device_missing": r["is_new_device_missing"],
        "has_30d_history": r["has_30d_history"], "no_avg_history": r["no_avg_history"],
        "tx_count_30d_past": r["tx_count_30d_past"],
    }


st.set_page_config(page_title="Finlora Fraud Risk Queue", layout="wide")
st.title("Finlora - Fraud Risk Scoring & Review Queue")
st.caption("Random Forest model | thresholds: review >= 0.5, high-priority >= 0.8")

artifact = load_artifact()
df = load_data()
default_thr = artifact["default_threshold"]
high_thr = artifact["high_priority_threshold"]

tab_score, tab_queue = st.tabs(["Single transaction", "Review queue"])

# ---- single-transaction scoring view ----
with tab_score:
    st.markdown("Pick a transaction from the dataset to score, then edit any field below.")
    idx = st.slider("Transaction row", 0, len(df) - 1, 0)
    raw = row_to_raw(df.iloc[idx])
    with st.expander("Edit transaction fields", expanded=False):
        c1, c2, c3 = st.columns(3)
        raw["amount"] = c1.number_input("amount", value=float(raw["amount"]))
        raw["transaction_velocity_1h"] = c2.number_input("velocity_1h", value=float(raw["transaction_velocity_1h"]))
        raw["is_cross_border"] = c3.selectbox("is_cross_border", [0, 1], index=int(raw["is_cross_border"]))
        raw["is_new_device"] = st.selectbox(
            "is_new_device", ["known", "new", "unknown"],
            index=["known", "new", "unknown"].index(raw["is_new_device"]),
        )
        raw["account_age_days"] = st.number_input("account_age_days", value=float(raw["account_age_days"]))

    score, contribs = score_transaction(raw, artifact)
    if score >= high_thr:
        band = "HIGH PRIORITY"
    elif score >= default_thr:
        band = "REVIEW"
    else:
        band = "low risk"
    st.metric("Risk score", "{:.3f}".format(score), delta=band)
    st.markdown("Thresholds - review >= {}, high-priority >= {}".format(default_thr, high_thr))
    st.markdown("**Top contributing signals:**")
    for feat, val in contribs:
        st.write("- `{}` - contribution {:.4f}".format(feat, val))

# ---- prioritised review queue view ----
with tab_queue:
    st.markdown("Transactions scored by the Random Forest, sorted by risk (highest first).")
    n_show = st.slider("Rows to show", 50, 500, 100, step=50)
    with st.spinner("Scoring transactions..."):
        scores, top1 = [], []
        head = df.head(n_show * 3)
        for _, r in head.iterrows():
            s, c = score_transaction(row_to_raw(r), artifact)
            scores.append(s)
            top1.append(c[0][0] if c else "")
        sub = head.copy()
        sub["risk_score"] = scores
        sub["top_signal"] = top1
        sub = sub.sort_values("risk_score", ascending=False).head(n_show)

    def band_of(s):
        return "HIGH" if s >= high_thr else ("REVIEW" if s >= default_thr else "low")
    sub["band"] = sub["risk_score"].apply(band_of)
    st.metric("High-priority flags in view", int((sub["band"] == "HIGH").sum()))
    st.dataframe(
        sub[["transaction_id", "account_id", "amount", "channel", "merchant_category",
             "is_cross_border", "is_new_device", "risk_score", "band", "top_signal"]],
        use_container_width=True,
    )

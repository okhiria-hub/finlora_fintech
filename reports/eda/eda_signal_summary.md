# EDA — One-page summary of fraud signals

## Overall
- Dataset: 126,000 transactions, **2.66% fraud rate** (heavily imbalanced).

## Strongest signals (carry forward to feature engineering)
1. **amount_to_avg_ratio** — fraud median is far higher than legitimate; the
   single most telling behavioural feature.
2. **transaction_velocity_1h** — fraud transactions have markedly higher recent
   velocity (account-takeover pattern).
3. **is_new_device == 1** — new-device transactions show elevated fraud rate.
4. **is_cross_border == 1** — cross-border transactions over-index on fraud.
5. **merchant_category** — Gambling/Gaming, Crypto Exchange and Wire Transfer
   concentrate the highest fraud rates.
6. **status == Reversed** — ~33% fraud, BUT this is post-transaction info and
   must be EXCLUDED from real-time scoring features (leakage guard).
7. **account_age_days** — very young accounts (0-7d) over-index on fraud.

## Weaker / contextual signals
- **channel** — Card Not Present and API/Integration slightly over-index.
- **hour_of_day** — small uptick late at night; useful as a context feature.
- **currency / country** — correlated with cross-border more than fraud itself.

## Rule-based baseline (to beat)
- Fixed-threshold rule (amount>100k OR velocity>=5 OR cross-border OR new device)
  fires on a large share of transactions and has LOW precision — exactly the
  "high false-positive" pain the project is meant to fix.

## Notes for modeling
- Use stratified split + class weighting (imbalanced target).
- Drop identifiers and free text (transaction_id, description, merchant_name,
  account_holder_name, device_id).
- Exclude `status` from features (target leakage).
- Log-transform `amount` and `amount_to_avg_ratio` to tame long tails.

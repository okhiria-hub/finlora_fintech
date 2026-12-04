# What makes a transaction look risky — analyst cheat sheet

A transaction gets a HIGH fraud probability when several of these are true at once:

1. **It is far larger than this account's usual activity.**
   `amount_to_avg_ratio` is the single biggest driver. A transaction 5-10x the
   account's 30-day average is a red flag, especially for accounts that normally
   make small payments.

2. **The account is firing many transactions in a short window.**
   High `transaction_velocity_1h` suggests automated or takeover behaviour — a
   human does not make 10+ transactions in an hour.

3. **It comes from a device the account has never used.**
   `is_new_device == 1` is a strong signal, especially combined with cross-border.

4. **It crosses borders.**
   `is_cross_border == 1` raises risk; the combination "new device + foreign
   country" is one of the highest-risk patterns in the data.

5. **The account is very young.**
   `account_age_days < 7` (or even < 30) over-indexes on fraud. Newly opened
   accounts moving large money deserve extra scrutiny.

6. **The merchant category is high-risk.**
   Gambling/Gaming, Crypto Exchange and Wire Transfer carry the highest fraud
   rates in the data.

7. **The amount itself is very large.**
   Raw `amount` matters but less than the *ratio to the account's baseline* — a
   $10k transaction is normal for one account and alarming for another.

Conversely, a transaction looks SAFE when it is close to the account's average,
on a known device, domestic, and in a low-risk category. The model combines all
these signals into a single 0-100 risk score so analysts can prioritise.

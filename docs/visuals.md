# Visuals: MNQ Event-Level Backtests

This page links to saved charts for the most promising behavioral rule(s). All plots are generated from `derived/mnq_state_at_decision.csv` and live under `derived/plots/`.

Rule R1 (promising)
- Definition: decision_type = REDUCE AND hour_of_day ∈ [14,16] AND adds_so_far ≥ 3 AND max_abs_qty_so_far ≥ 3.
- Label: reverse at decision, exit at trader’s final close; net = gross − 4 ticks slippage (2+2).
- Splits: Train 2025‑03..06; Val 2025‑07; Test 2025‑08‑01..22.

Charts
- Monthly avg net ticks: `derived/plots/r1_monthly_avg_net.png`
- Cumulative net ticks (Train): `derived/plots/r1_cum_net_train.png`
- Cumulative net ticks (Val): `derived/plots/r1_cum_net_val.png`
- Cumulative net ticks (Test): `derived/plots/r1_cum_net_test.png`
- Distribution (Test net ticks): `derived/plots/r1_hist_net_test.png`

Notes
- These visuals use reverse‑to‑close labels. For stop/target logic (±8 ticks first‑hit) and MFE/MAE visuals, we will need bar/tick data.
- See also: `derived/mnq_rule_reduce_1416_adds3_size3_monthly.csv` for monthly table; and `derived/mnq_candidates.csv` for per‑split metrics.


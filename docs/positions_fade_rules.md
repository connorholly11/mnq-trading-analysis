# Positions-Based FADE Rules (Leak-Free)

This document replicates the three closed-trade FADE rules you specified, using MNQ positions data. All artifacts live under `derived/positions_rules/`.

## Data & Ordering
- Source: `derived/positions_mnq.csv` (pipe `|`; closed trades, MNQ only).
- Sort by `Account`, then `EntryDate` (critical for leak-free cumcount/cumsum).
- Per-account-day features use the trade’s EntryDate (assumed ET day boundary).

## Features (computed leak-free at entry)
- `trades_today`: count of prior trades for (`Account`, EntryDate date) using `cumcount()` logic.
- `daily_pnl_before`: cumulative NetPl for the (`Account`, date) strictly before current row: group cumsum(NetPl) − current NetPl.
- `ticks_moved`: ((ExitPrice − EntryPrice) × sign(Qta)) / 0.25 (per contract); used only to label outcomes.
- `fade_ticks`: −1 × `ticks_moved` (PnL for FADE at entry; no slippage in this replication).

## Rules
1) Deep Drawdown Fade
- Signal: `trades_today ≥ 15` AND `daily_pnl_before ≤ −800`.
- Action: FADE.

2) Size Escalation Fade
- Signal: `abs(Qta) ≥ 5` AND `daily_pnl_before < −300`.
- Action: FADE.

3) Overtrading Fade
- Signal: `trades_today ≥ 20`.
- Action: FADE.

## Splits
- Chronological 60/20/20 by `EntryDate`: TRAIN / VAL / TEST.

## Outputs
- `derived/positions_rules/positions_fade_decisions.csv` — one row per trade with features + rule flags.
- `derived/positions_rules/positions_fade_results.csv` — metrics per rule × split (`n`, `avg_ticks`, `median_ticks`, `winrate_pct`, `t_stat`).

## Results (ticks per trade; no slippage)
- DeepDD_Fade
  - ALL n=3067 avg 14.73; TRAIN 15.73; VAL 11.28; TEST 15.00
- SizeEscalation_Fade
  - ALL n=7236 avg 4.36; TRAIN 3.92; VAL 3.08; TEST 6.44
- Overtrading_Fade
  - ALL n=60760 avg 1.54; TRAIN 2.04; VAL 1.70; TEST 0.17

Notes
- This faithfully implements your replication spec on MNQ-only positions. If you want slippage or per-trade contract weighting (by abs(Qta)), we can extend it.
- We can also add a shuffle test (shuffle EntryDate per Account) to smoke-test leakage; clean rules should randomize performance.


Event-Level FADE Miner Outputs (Leak-Free, 2+2 slippage)

This folder contains leak-free backtest artifacts produced from the enriched MNQ event stream.

Data & Guardrails
- Source: derived/transformed_mnq_enriched.csv (event-level, MNQ).
- Sorting: Account, Symbol, DateTime, TradeID (stable tie-break) before feature generation.
- Ladders: start at 0→±1 or sign flip; end at 0 or flip. Reverse closes prior ladder.
- Decision events: Open/Increase only (we can act at those timestamps).
- Features at decision time only: adds_so_far, time_since_entry_s, hour_of_day, etc.; no labels or future outcomes used.
- Labels: reverse-to-close, used only for outcome measurement; slippage variants:
  - reverse_ticks_to_close (no slippage)
  - net_entry2 = reverse_ticks_to_close − 2 ticks (entry only)
  - net_entry2_exit2 = reverse_ticks_to_close − 4 ticks (entry and exit)

Files
- decision_events.csv: per decision with features + FADE labels (0/−2/−4 ticks)
- fade_strategy_results_with_slippage.csv: policy metrics (ALL/TRAIN/VAL/TEST × slippage)
- fade_hour_perf_with_slippage.csv: FADE averages by entry hour (−4 ticks)
- fade_hourly_slippage.png: hourly bar chart (−4 ticks)
- fade_adds_perf.csv: FADE averages by adds_so_far bin (−4 ticks)
- top_policies_table.csv: ranked table of top policies (−4 ticks)
- digest.json: summary of top policies by avg and t-stat (−4 ticks)

Recommended Policies (−4 ticks total slippage)
- FADE heavy + time-gate ≥10 min (adds_so_far ≥ 3 AND time_since_entry ≥ 600s): avg ≈ +8.8 ticks (n ≈ 971)
- FADE heavy + exclude 01–07 ET + time-gate ≥10 min: avg ≈ +9.5 ticks (n ≈ 908)

Notes
- For stop/target logic or MFE/MAE, integrate bar/tick data to compute first-hit ±8 ticks. Reverse-to-close is leak-free but path-agnostic.
- Timestamps assumed ET for hour/day features; adjust if your source is UTC.

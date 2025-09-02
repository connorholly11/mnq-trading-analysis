# MNQ Analyses Plan (Multi‑Agent)

Purpose: define parallel analysis tracks on MNQ using `working/positions_mnq.csv`. Each agent writes scratch outputs under `working/run-YYYYMMDD/agent-<n>/` and promotes finalized artifacts to `derived/` with clear names. Keep it simple and reproducible.

Common input
- Dataset: `working/positions_mnq.csv` (pipe `|`, CRLF). Columns: Account, Acc. Id, Balance, Symbol, Currency, EntryDate, ExitDate, EntryPrice, ExitPrice, Qta, PL, NetPl.
- Parsing: sep='|', strip '\r'. Side = sign(Qta).
- Time: treat timestamps consistently (document UTC vs ET if used).

Outputs convention
- Scratch: `working/run-YYYYMMDD/agent-<n>/...`
- Final: `derived/mnq_<topic>.csv` or `.parquet`
- Note: add a short entry in `notes/` summarizing outputs and sanity checks.

Agent 1 — Data Health, Ladders, Events
- Goals:
  - Basic QC: row count, header, nulls, outliers, malformed symbols.
  - Symbol/tick validation for MNQ (tick size 0.25 pt; estimate if needed).
  - Ladder reconstruction per Account×Symbol×side:
    - Maintain running position; label ADD/REDUCE/CLOSE/FLIP.
    - Aggregate: adds per trade, max size (heat), average entry, holding times.
- Deliverables:
  - `derived/mnq_position_events.csv` (row-level with event labels)
  - `derived/mnq_ladder_stats.csv` (per trade/ladder rollups)
  - QC report (counts, anomalies) in `notes/`.

Agent 2 — Performance & Distribution Stats
- Goals:
  - Win rate, expectancy (mean NetPl), median/percentiles, volatility of outcomes.
  - By time-of-day (hour), by weekday, by account cohort (e.g., deciles by activity).
  - Holding time distributions; P&L per minute in trade.
- Deliverables:
  - `derived/mnq_perf_summary.csv` (overall + by hour/weekday)
  - `derived/mnq_hold_stats.csv`
  - `derived/mnq_account_cohorts.csv` (top/bottom cohorts by stable metric)

Agent 3 — State‑at‑Entry Features (Copy/Fade/Ignore)
- Goals:
  - Build a snapshot at each EntryDate capturing “state”:
    - Current ladder size, avg entry price, number of adds so far, time since last exit.
    - Recent performance features (e.g., rolling NetPl per account), streak indicators.
    - Time-of-day features (session flags, hour/minute bins).
  - Evaluate simple policies with tick-based thresholds (e.g., take-profit/stop at ±8 ticks) and estimate outcome rates.
- Deliverables:
  - `derived/mnq_state_at_entry.csv` (feature matrix)
  - `derived/mnq_policy_eval_8ticks.csv` (basic metrics for ±8 tick policy)

Agent 4 — Execution Quality & Microstructure
- Goals:
  - Tick-normalized metrics: ticks_moved = round((Exit−Entry)/tick_size), PL in ticks.
  - Scale-in/out effectiveness: does adding improve average entry? partial exit impact.
  - Micro-timing: outcomes by entry minute, clustering of quick scratches vs runners.
- Deliverables:
  - `derived/mnq_ticks_metrics.csv`
  - `derived/mnq_scale_effectiveness.csv`
  - `derived/mnq_micro_timing.csv`

Coordination & Final Gather
- Each agent adds a short note in `notes/` with file list and sanity checks.
- Final aggregation: create `derived/mnq_overview_summary.md` linking key outputs and top findings.
- Keep scope MNQ‑only; do not pull NQ/MES until explicitly requested.


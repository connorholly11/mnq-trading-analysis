# Traders Launch — Modeling Context

This document captures key decisions, assumptions, and goals for using our sim trade data to build algorithms and models. It guides future contributors (including AI assistants) on what data to use, how to derive core features, and what remains open for input.

## Canonical Data Choice
- Source of truth: `original/TradeList_positions.csv` (pipe `|`, CRLF line endings).
- Rationale: tick-aligned prices suitable for tick/point-based features and ladder reconstruction.
- Portfolio/other exports are out of scope here and not referenced.

## Files & Folders
- `original/TradeList_positions.csv` — closed-trade rows (pipe `|`, CRLF).
- `original/transformed_trades.csv` — event-level trades with `Operation` and `PositionQuantity` (CSV).
- `derived/positions_mnq.csv` — MNQ-only closed-trade dataset for summaries/QA (not used for feature engineering).
- `derived/positions_nq_mes.csv` — NQ + MES closed-trade dataset for later generalization.
- `derived/transformed_mnq.csv` — MNQ-only event-level dataset for algorithm R&D.
- `working/transformed_mnq.csv` — symlink to derived/transformed_mnq.csv (primary working dataset).
- `notes/` — short run notes (what changed, outputs written, checks).
- Note: `traders-launch-info.md` and `TradeList_portfolio.csv` have been removed from scope to keep this repo data-focused. Portfolio-based QA is optional and currently inactive.

## Reference: David Notes (summary)
- Prior analyses (docs/david) used a smaller MNQ dataset with many engineered columns (streaks, rolling P&L, time-of-day, gaps, distance-to-drawdown/target, etc.). The “position.tm” and “queue” mentioned there refer to the full dataset scope; treat those docs as guidance, not as canonical schema.
- Relation to our files:
  - Event-level fields like Operation (Open/Increase/Decrease/Close) and PositionQuantity exist in `original/transformed_trades.csv` and help reconstruct ladders precisely. Our current canonical dataset is positions (closed-trade rows) via `working/positions_mnq.csv`.
  - We can derive streaks, rolling stats, and state-at-entry features directly from positions by reconstructing ladders; drawdown/target distances are out-of-scope here unless plan data is added later.
- Lessons captured there: prefer simple, tick-based policies and robust time splits; many complex pattern strategies overfit and degraded OOS. Ignore AutoGluon specifics for now.

## Analysis Plan (MNQ)
- See `docs/mnq_analyses.md` for a four-agent breakdown: (1) QC & ladders, (2) performance distributions, (3) state-at-entry + ±8-tick policy, (4) execution quality & microstructure.

## High-Level Goals
- Reconstruct ladders per Account × Symbol to detect ADD/REDUCE/CLOSE/FLIP.
- Generate features for “copy / fade / ignore” decisions and strategy discovery.
- Keep it simple and data-first (no account-plan rules in this repo).
- Produce clean canonical datasets (Parquet/CSV) for modeling and dashboards.

## Keep It Simple (scope)
- Primary symbol scope: MNQ (training/validation/testing). Secondary: NQ/MES as held-out generalization.
- Optimize and evaluate in ticks/points (not dollars) for cross-symbol comparability.
- No profit-target/drawdown logic here; that belongs in product rules, not data prep.

## Simple Process
- Train on `derived/positions_mnq.csv` with a chronological split (train → val → test by EntryDate).
- Freeze decisions; evaluate the final model on `derived/positions_nq_mes.csv` as out-of-domain held-out.
- Use ticks/points for thresholds (e.g., 8 ticks); convert to $ only for reporting.

## Derived Data Layers (to build)
1) executions (from positions)
- Normalize types; parse timestamps; standardize symbols; keep raw prices and quantities.
- Add tick-normalized columns later (see below).

2) position_events (adds/reductions)
- For each Account × Symbol × side (side from `Qta` sign):
  - Maintain running signed position; label events:
    - ADD: abs(position) increases, sign unchanged
    - REDUCE: abs(position) decreases, sign unchanged
    - CLOSE: position → 0
    - FLIP: sign changes across 0 (close then open)
- Compute per-leg stats: leg size, avg entry, realized P&L (choose FIFO or LIFO), holding time.

3) account_equity (optional — paused)
- Simple equity curve only, if needed: equity_t = starting reference + cumulative(NetPl).
- No plan thresholds, targets, or drawdown logic maintained here.

4) trader_stats (rollups)
- Per Account/Day (and per Symbol/Session): win rate, expectancy, Sharpe/Sortino (NetPl), avg hold, max size (heat), adds per trade, streaks, time-of-day skews, symbol-normalized performance.

## Tick-Normalized Features
- Maintain a tick table per symbol: tick_size and tick_value.
- Derive: entry_tick, exit_tick, ticks_moved = round((Exit-Entry)/tick_size), pl_in_ticks = PL / (abs(Qta)*tick_value).
- Build features from tick-aligned columns; keep raw prices for accounting reference.

## Sessions & Timezone
- Store timestamps in UTC and US/Eastern.
- Label session: NYC (09:30–16:00 ET) vs 22-Hour / Extended (18:00–16:00 ET), per program rules.

## QA & Reconciliation
- Optional: if a portfolio export is available in the future, reconcile aggregates by Account/Symbol/Day with a drift alert threshold (e.g., >0.1%).
- CRLF handling: strip `\r` on ingest; delimiter is `|`.

## Privacy & Ops Notes
- Anonymize/alias internal IDs before sharing outside TL.
- Version outputs with dataset date and a short hash of input files.

## Data Hygiene (Important)
- Do not modify or write into any `original/`, `dont-touch/`, or similarly named protected folders. Treat them as read-only archives of source exports.
- Write all derived artifacts (cleaned CSV/Parquet, reports) into the `derived/` folder; use timestamped/run-hash naming as needed.

## Symbol Scope (current)
- Primary: MNQ and NQ (~88% of all trades) — sufficient sample for modeling.
- Optional: MES and ES (MES has meaningful volume; ES is smaller but useful for checks).
- Defer: GC/MGC, CL/MCL, and other low-volume roots until more data accrues.
- Handle anomalies: map or exclude malformed roots (e.g., `QQQ&`) and single-digit counts (e.g., NG, M6E/M6B).

---

## Open Questions (please provide answers)
1) Account plan mapping
- For each `Account`, what are: Plan Size (100k/200k/300k), Session (NYC vs 22-Hour), Split (55%/80%), StartBalance, ProfitTarget, EOD Drawdown amount?
- If StartBalance varies from plan nominal, provide the actual starting balance per account.

2) Fees & P&L
- Are `PL` and `NetPl` definitions consistent across rows (e.g., NetPl after all fees/commissions)? Any per-contract fees we should model explicitly?
- Any multi-currency cases besides USD?

3) Tick specs
- Do we have an authoritative tick_size and tick_value table per symbol (e.g., ES, NQ, MES, MNQ, CL, etc.)? If yes, please provide; if not, should we infer from data initially?

4) Timezone ground truth
- Are CSV timestamps recorded in UTC or local exchange/ET? Any known DST quirks from the OMS export?

5) Stage flags
- Do we need to separate evaluation vs funded sim accounts? Is there a field or external lookup to flag stage per Account and date range?

6) Real-time vs batch
- Are we building for batch analytics only, or do we need to support near-real-time “copy/fade/ignore” decisions? If real-time, define required latency and feature set at entry time.

7) P&L matching policy
- When allocating realized P&L on partial exits within ladders, should we use FIFO or LIFO? (Pick one for consistency.)

8) Outputs & storage
- Preferred formats/locations for outputs (Parquet/CSV, folder structure)?
- Names for canonical tables: `executions.parquet`, `position_events.parquet`, `account_equity.parquet`, `trader_stats.parquet`?

9) KPIs & modeling targets
- What are our success metrics (e.g., live copy-trade Sharpe, hit-rate, net expectancy after fees/slippage)?
- Primary strategy focus: copy strongest traders, fade specific patterns, risk filters, or ensemble?

10) Data windows & filters
- Date range to include/exclude? Any accounts/symbols to blacklist (e.g., test accounts)?

---

## Next Steps (once questions are answered)
1) Build ingestion + normalization for `TradeList_positions.csv`.
2) Generate `position_events` with add/reduce labels and per-leg stats (FIFO/LIFO per decision).
3) Construct `account_equity` with distance_to_target and dd_buffer (requires plan mapping).
4) Produce `trader_stats` rollups and a recon report vs `TradeList_portfolio.csv`.
5) Package outputs (Parquet/CSV) and document a simple data dictionary.

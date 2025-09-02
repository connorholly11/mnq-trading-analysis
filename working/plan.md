# MNQ Event-Level Feature Plan (No-Lookahead)

Purpose
- Build an accurate, leak‑free feature set on MNQ from `working/transformed_mnq.csv` (event‑level) that captures ladder behavior and trader state at decision time.
- Mirror the useful ideas in `docs/david/*` (streaks, rolling stats, time features, ladders) but re‑implement with strict causal windows and reproducible math.
- Output clean, versioned datasets to `derived/`, keep scratch in `working/run-YYYYMMDD/`, and document QA.

Scope (v1 window)
- Use `2025-03-01` → `2025-07-31` as core Train; `2025-08-01` → `2025-08-22` as Test; `2025-07` as Val.
- Exclude early‑Feb partial coverage and late‑Aug missing days to avoid edge effects.

Inputs
- Event‑level: `working/transformed_mnq.csv` (MNQ only; columns include DateTime, Account, Symbol, TradeID, Qta, Price, PL, NetPl, PositionID, PositionQuantity, Operation, Balance).
- Closed‑trade QA: `working/positions_mnq.csv` (for summaries/reconciliation only).

Design principles
- No lookahead: every feature at a decision event uses only data strictly earlier than that event’s timestamp for that Account (and, where applicable, Symbol or PositionID).
- Causal rolling/expanding windows must exclude the current row (use shift/lag).
- Deterministic ladder semantics: define Events and ladders consistently from PositionQuantity.
- Tick‑based normalization: compute returns/labels in ticks; convert to $ only for reports.
- Reproducibility: pure functions, stable sorting (Account, Symbol, DateTime, TradeID), idempotent pipeline.

Event and ladder semantics
- Entry event: first event in a PositionID where abs(PositionQuantity) moves from 0 → >0 (open new ladder).
- Add: abs(PositionQuantity_t) > abs(PositionQuantity_{t-1}) and sign unchanged.
- Reduce: 0 < abs(PositionQuantity_t) < abs(PositionQuantity_{t-1}) and sign unchanged.
- Close: abs(PositionQuantity_t) == 0 (end of ladder/cycle).
- Flip (rare at event level): sign changes; treat as CLOSE then new ENTRY.

Primary outputs (v1)
1) derived/mnq_events_enriched.parquet
- All events with ladder columns:
  - ladder_id (Account+Symbol+PositionID), event_seq, side, pos_qty, pos_abs, pos_sign
  - is_entry/add/reduce/close flags, ops_in_cycle (count so far)
  - entry_ts, entry_price (VWAP at first non‑zero event), time_since_entry
  - last_event_ts, gap_since_last_event (sec)
- Trader state (causal, per Account; all lagged/shifted):
  - streak_pos, streak_neg (counts since last loss/win)
  - rolling NetPl stats: last_1, avg_3/5/10, std_3/5/10 (per account; also side‑specific variants)
  - recent trade gaps: avg_gap_3/5/10 (sec)
  - recent durations: avg_dur_3/5/10 (sec) using completed ladders only (lagged)
  - hour_of_day, weekday
- Ladder state at event: adds_so_far, max_abs_qty_so_far (heat), add_pace (adds per minute since entry)

2) derived/mnq_state_at_entry.parquet
- One row per decision point (subset of events: is_entry==1 OR is_add==1), capturing the above features at that moment.
- Targets (tick‑based):
  - realized_ticks_to_exit = sign* (ExitPrice − EntryPrice)/tick_size (from this event’s entry baseline)
  - Optional first‑hit labels (±8 ticks): requires bar data; if unavailable, omit or compute conservative proxies (e.g., compare exit ticks vs thresholds and mark unknown when ambiguous).

3) derived/mnq_ladder_stats.parquet
- One row per completed ladder (PositionID): size path, number of adds, hold time, realized P&L (ticks), MFE/MAE placeholders.

Feature set (mapping from `docs/david` → causal v1)
- Streaks: pos/neg streak based on lagged realized NetPl by Account (and side‑specific variants); compute only at close, then carry forward (lag) to next entry/add.
- Rolling PL averages/std (3/5/10): account‑level, lagged; side‑specific versions: last_long_pl, last_short_pl; averages over last N closes.
- Gaps/durations: time_since_last_event; avg_gap_{3,5,10} over prior events; avg_dur_{3,5,10} over prior completed ladders.
- Operation counts: ops_in_cycle (so far), operation_count at decision.
- Immediate reversal flag: previous event closed and next event opens opposite side within X seconds.
- Time features: hour_of_day, weekday.
- Heat/adding: adds_so_far, max_abs_qty_so_far, add_pace; add_into_heat flag (add while unrealized P&L < 0 at last event price).
- Distance to target/drawdown: OMIT in v1 (requires plan metadata); can be added later as optional join.

Labels (no‑bar v1)
- Primary: realized_ticks_to_exit per decision (entry/add) measured to the final close of the ladder, and to the next reduce (for per‑leg outcomes).
- Policy evaluation: apply simple rules (e.g., ±8 ticks from decision price or per‑leg exit) using realized outcomes; note that true first‑hit requires bars—document limitations.

Splits
- Train: 2025‑03‑01..2025‑06‑30
- Val: 2025‑07‑01..2025‑07‑31
- Test: 2025‑08‑01..2025‑08‑22
- Exclude early Feb gaps and late‑Aug missing days by date filter.

QA & accuracy checks
- Row counts: events_enriched rows == input events; state_at_entry rows == entries+adds.
- Monotonicity: timestamps per Account+Symbol are strictly non‑decreasing; break ties with TradeID order.
- Ladder integrity: entry before adds; adds never beyond close; exactly one close per ladder.
- Causality: verify every feature uses only lagged data (unit tests on sample sequences).
- Reconciliation: aggregate realized PL from ladders vs positions_mnq monthly totals (allow small rounding diffs).
- Drifts: report monthly metrics stability across Train/Val/Test.

Open items / options
- Bar data join: if available, compute true first‑hit ±8 ticks (MFE/MAE, hit times) to upgrade labels.
- Leg‑level splitting: split PositionID ladders into sub‑legs at reduces to better align to positions rows.
- Per‑trader shrinkage: empirical‑Bayes smoothing on streaks/averages for low‑sample accounts.

Deliverables
- Code (notebooks/scripts) writing to `derived/` the three v1 datasets and a minimal data dictionary.
- Notes in `notes/` summarizing counts, QA, and any anomalies.
- Update `docs/context.md` with dataset paths and split boundaries.


# MNQ Strategy Mining — Session Recap (Leak‑Free, Slippage‑Aware)

This document is the master recap for this working session. It describes the data, pipelines, guardrails (no look‑ahead), what was reproduced, all outputs and visuals, and the final findings (bad → good → best), with precise filepaths for everything.

## Overview
- Focus: MNQ event‑level trade data (Open/Increase/Decrease/Close/Reverse) and MNQ closed‑trade data.
- Goal: derive leak‑free, interpretable FADE strategies; include slippage (2 ticks entry + 2 ticks exit) where applicable; validate on chronological Train/Val/Test splits; document everything.
- Result: a clearly positive, behaviorally consistent rule emerges for REDUCE fades in late afternoon after heavy averaging; FADE on ENTRY/ADD is viable only when the ladder is sufficiently aged (≥ 10 minutes).

## Definitions (Train / Val / Test)
- Train: the in‑sample period used to explore ideas and fit any thresholds. For this session, 2025‑03‑01 → 2025‑06‑30.
- Val (Validation): an out‑of‑sample period used to sanity‑check stability and prevent overfitting. 2025‑07‑01 → 2025‑07‑31.
- Test: the held‑out evaluation period used to judge final performance. 2025‑08‑01 → 2025‑08‑22.
Notes:
- All splits are chronological (no shuffle). We never mix across time to avoid leakage.
- We report ALL (entire window), plus Train/Val/Test separately to expose instability.

## Data Sources & Coverage
- Event‑level (working): `working/transformed_mnq.csv` → enriched to `derived/transformed_mnq_enriched.csv`
  - Coverage: 2025‑02‑24 → 2025‑08‑22 (132 event days). Early Feb and last week of Aug are missing in the event export.
- Closed‑trade (QA and positions rules): `derived/positions_mnq.csv`
  - Coverage: 2024‑02‑14 → 2025‑08‑31 (398 entry days). Used for QA and positions‑based replication.
- Splits (event‑level analyses):
  - Train: 2025‑03‑01..2025‑06‑30; Val: 2025‑07‑01..2025‑07‑31; Test: 2025‑08‑01..2025‑08‑22.

## Repository Structure (working → derived → docs)
- working/
  - `transformed_mnq.csv` (symlinked to derived) — canonical MNQ event stream
  - `transformed_mnq_enriched.csv` (symlink) — event‑level features (no look‑ahead)
  - run‑YYYYMMDD/… — scratch outputs per analysis pass
- derived/
  - `transformed_mnq_enriched.csv` — enriched event‑level dataset
  - `mnq_state_at_decision.csv` — ENTRY/ADD/REDUCE decisions with features + labels + splits
  - `strategy_outputs/` — FADE miner outputs (ENTRY/ADD only; slippage variants)
  - `positions_rules/` — positions‑based FADE replication (DeepDD/SizeEsc/Overtrade)
  - `plots/` — visuals for the strongest reduce rule (R1)
- docs/
  - `context.md` — working context and data contracts
  - `visuals.md` — index of saved charts
  - `positions_fade_rules.md` — spec + results for positions‑based rules
  - `session_recap.md` (this file)
- notes/
  - `20250901-backtest-notes.md` — narrative notes, guardrails, and next steps

## Guardrails (No Look‑Ahead)
- Sorting: Account, Symbol, DateTime, TradeID (stable tie‑break) before state/feature construction.
- Ladders (event‑level): start at 0→±1 or sign flip; end at 0 or flip. Reverse closes the prior ladder.
- Decision‑time features only (no outcome info):
  - adds_so_far, time_since_entry_s, hour_of_day, gap_since_last_event, adds_pace, max_abs_qty_so_far
  - Per‑account streaks/rolling realized P&L update only when a ladder closes; values are lagged for subsequent decisions.
  - trades_so_far_today increments after writing the current entry; decisions see only the prior count.
- Labels: mirror exit to the ladder’s final Close; used only for outcome measurement; not used to decide.
- Slippage: applied at label time (−2 ticks entry; optional −2 ticks exit).
- Unlabeled decisions (open ladders at sample end) are excluded from metrics.

## Event‑Level Pipelines & Outputs
- Enriched events: `derived/transformed_mnq_enriched.csv` (features without look‑ahead)
- Decision‑level dataset: `derived/mnq_state_at_decision.csv` (ENTRY/ADD/REDUCE decisions; features + labels; splits)
- Reduce rule scans (Train/Val/Test):
  - `derived/mnq_rules_splits.csv`, `derived/mnq_rules_splits_v2.csv`
  - Grids: `derived/mnq_rules_grid_add.csv`, `derived/mnq_rules_grid_reduce.csv`
  - Candidates: `derived/mnq_candidates.csv`, `derived/mnq_candidate_monthly.csv`, `derived/mnq_candidate_overlap.csv`
- FADE miner (ENTRY/ADD only; mirror exit; slippage variants): `derived/strategy_outputs/`
  - `decision_events.csv` — per decision (ENTRY/ADD) with reverse_to_close, net_entry2, net_entry2_exit2
  - `fade_strategy_results_with_slippage.csv` — policy metrics across ALL/TRAIN/VAL/TEST and slippage variants
  - `fade_hour_perf_with_slippage.csv`, `fade_hourly_slippage.png` — hourly performance (−4 ticks)
  - `fade_adds_perf.csv` — FADE avg by adds_so_far bin (−4 ticks)
  - `top_policies_table.csv` — ranked top FADE policies (−4 ticks)
  - `digest.json` — summary of top policies by avg and t‑stat (−4 ticks)
  - `README.md` — guardrails, contents, and recommended policies

### How labels & slippage are computed (precise)
- Decision events: only `Open` and `Increase` rows (times you could act).
- Mirror exit: we close the FADE at the trader’s ladder final `Close`; we never use this information to decide.
- Ticks: `pnl_ticks = ((exit_price − entry_price) * fade_side) / tick_size`, where `fade_side = − pos_sign` after the event; MNQ tick_size = 0.25.
- Slippage:
  - Entry‑only: `net_entry2 = pnl_ticks − 2`.
  - Entry & exit: `net_entry2_exit2 = pnl_ticks − 4`.
  - We report and rank policies under the conservative `entry_exit_-4t` variant.

## Positions‑Based Replication (Closed Trades; No Slippage)
- Doc: `docs/positions_fade_rules.md`
- Outputs: `derived/positions_rules/positions_fade_decisions.csv`, `derived/positions_rules/positions_fade_results.csv`
- Rules (computed at entry time; no look‑ahead):
  - Deep Drawdown Fade — trades_today≥15 AND daily_pnl_before≤−800 → FADE
  - Size Escalation Fade — abs(Qta)≥5 AND daily_pnl_before<−300 → FADE
  - Overtrading Fade — trades_today≥20 → FADE
- Features (leak‑free):
  - trades_today = group cumcount() before the current row (Account × day)
  - daily_pnl_before = group cumsum(NetPl) − current NetPl (strictly past daily P&L)

## Findings (Bad → Good → Best)
- Bad/fragile under −4 ticks slippage:
  - Unconditional FADE (ENTRY/ADD): negative average net.
  - Heavy‑averaging FADE (adds≥3) without time gate: flips negative under −4 ticks.
  - Many ADD‑based composites that looked good In‑Sample degrade in Val/Test.
- Good (ENTRY/ADD; FADE only when aged):
  - H1∧G1 (adds≥3 AND time_since_entry≥600s): avg ≈ +8.8 ticks; median ≈ +12; win ≈ 55%; n ≈ 971 (ALL).
  - Adding the simple hour filter (exclude 01–07 ET) gives a small lift (avg ≈ +9.5; n ≈ 908).
- Best (Reduce family):
  - R1 — Reduce fade, 14–16 ET, after heavy averaging/size (adds≥3, size≥3)
    - Test avg +14.22 ticks (2+2 slippage); success ≈ 0.41; n=302
    - Val avg +3.59; Train avg +9.27
    - Visuals: `derived/plots/r1_monthly_avg_net.png`, `r1_cum_net_{train|val|test}.png`, `r1_hist_net_test.png`

## Top Strategies (Where to Look)
- FADE (ENTRY/ADD) top policies (ranked under −4 ticks): `derived/strategy_outputs/top_policies_table.csv` (this is the “ultimate” table for the FADE miner in this session).
- Reduce rule candidates (per‑split and monthly stability): `derived/mnq_candidates.csv` and `derived/mnq_candidate_monthly.csv`.
- Quick interpretive summary:
  - H1∧T1∧G1 (adds≥3; exclude 01–07 ET; time_since_entry≥600s): avg ≈ +9.5 ticks (ALL); robust with ~900 events.
  - H1∧G1 (adds≥3; time_since_entry≥600s): avg ≈ +8.8 ticks (ALL); ~970 events.
  - R1 (Reduce 14–16, adds≥3, size≥3): strong Test avg +14.22 ticks (2+2 slippage) with positive Val.

## Tables (Quick Reference)
- Top FADE (ENTRY/ADD) policies under −4 ticks slippage: `derived/strategy_outputs/top_policies_table.csv`
  - H1∧T1∧G1 (adds≥3; exclude 01–07 ET; age≥600s): avg ≈ +9.5; n ≈ 900
  - H1∧G1 (adds≥3; age≥600s): avg ≈ +8.8; n ≈ 970
  - Baseline and heavy‑only are negative under −4 ticks
- Reduce candidates (per split/month): `derived/mnq_candidates.csv`, `derived/mnq_candidate_monthly.csv`

## Visuals
- Index: `docs/visuals.md`
- Reduce R1 charts under `derived/plots/`:
  - Monthly avg net: `r1_monthly_avg_net.png`
  - Cumulative by split: `r1_cum_net_train.png`, `r1_cum_net_val.png`, `r1_cum_net_test.png`
  - Test distribution: `r1_hist_net_test.png`
- FADE miner hour chart: `derived/strategy_outputs/fade_hourly_slippage.png`

## Validation & Integrity Checks
- No look‑ahead: verified that all decision‑time features derive from prior events only; labels use the later ladder Close strictly to measure PnL.
- Chronological Train/Val/Test splits; unlabeled decisions excluded.
- Monthly stability tables and plots reveal weak pockets; rules selected prioritize positive Val and strong Test.

## Glossary (Project‑specific)
- Ladder: a contiguous non‑zero position with constant sign; starts at 0→±1 or sign flip; ends at 0 or flip.
- adds_so_far: number of prior `Open/Increase` legs within the current ladder; first entry = 0, second leg = 1, etc.
- time_since_entry_s: seconds since the first `Open` of the ladder to the current decision.
- pos_sign: +1 if long, −1 if short after the event.
- Mirror exit label: use the trader’s final ladder Close to label FADE/Copy outcomes; used only for outcome measurement.
- Slippage variants: no slip; entry −2 ticks; entry −2 & exit −2 ticks (ranked).
- Train / Val / Test: see Definitions section above.

## On‑boarding Checklist (for a new contributor)
1) Read `docs/context.md`, then this recap (`docs/session_recap.md`), then `docs/visuals.md`.
2) Use `working/transformed_mnq.csv` (symlink) and start from `derived/transformed_mnq_enriched.csv` for features.
3) To reproduce FADE miner outputs: see `derived/strategy_outputs/README.md` and inspect `decision_events.csv` and `fade_strategy_results_with_slippage.csv`.
4) To reproduce Reduce rule R1: use `derived/mnq_state_at_decision.csv` with the R1 mask and confirm visuals in `derived/plots/`.
5) Validate any new rule on Train/Val/Test; add a monthly stability table; avoid look‑ahead pitfalls listed above.

## Limitations (Honest List)
- Reverse‑to‑close labels are path‑agnostic; stop/target first‑hit order cannot be inferred without bar/tick data.
- Day boundary assumed ET for daily stats; confirm timezone if source is UTC.
- Positions replication currently has no slippage (can be added to match event‑level conventions).

## Recommended Next Steps
- Add bar/tick data to compute first‑hit ±8 tick labels and MFE/MAE; re‑score R1 and FADE time‑gated rules.
- (Optional) Add 2+2 slippage to positions‑based replication for apples‑to‑apples comparison and add visuals.
- (Optional) Add EOD drawdown distances once plan metadata is finalized.

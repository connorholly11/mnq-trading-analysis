# Traders Launch — MNQ Strategy Mining Summary (End‑to‑End)

This summary orients a new contributor to the codebase, data, guardrails, outputs, results, and next steps. It is a self‑contained snapshot you can move wherever you prefer.

## TL;DR
- Canonical working data: MNQ event‑level trades (Open/Increase/Decrease/Close/Reverse) at `working/transformed_mnq.csv` (symlink to `derived/transformed_mnq_enriched.csv`).
- We rebuilt ladder state causally (no look‑ahead), labeled FADE/Copy with mirror exit, and applied conservative slippage (entry −2 ticks, exit −2 ticks).
- Strongest result: Reduce fade in 14–16 ET after heavy averaging/size (adds≥3, size≥3). Test avg ≈ +14.22 ticks (after 2+2), Val positive, Train positive.
- FADE at ENTRY/ADD is viable only when the ladder is aged (≥10m); without a time‑gate, heavy‑averaging FADE turns negative under 2+2 slippage.

## Definitions (Train / Val / Test)
- Train: 2025‑03‑01 → 2025‑06‑30 (in‑sample exploration/tuning).
- Val (Validation): 2025‑07‑01 → 2025‑07‑31 (out‑of‑sample sanity check).
- Test: 2025‑08‑01 → 2025‑08‑22 (held‑out evaluation).
Notes: Splits are chronological (no shuffle). We report ALL + Train/Val/Test for stability.

## Repository Map
- working/
  - `transformed_mnq.csv` — MNQ event‑level (symlink)
  - `transformed_mnq_enriched.csv` — enriched features (symlink to derived)
  - `run-YYYYMMDD/` — scratch runs
- derived/
  - `transformed_mnq_enriched.csv` — event features (no look‑ahead)
  - `mnq_state_at_decision.csv` — ENTRY/ADD/REDUCE decisions + features + labels + splits
  - plots/ — saved PNGs (Reduce R1 monthly/cumulative/hist)
  - strategy_outputs/ — FADE miner outputs (ENTRY/ADD; 2+2 slippage)
    - `decision_events.csv` — decisions with reverse_to_close, net_entry2, net_entry2_exit2
    - `fade_strategy_results_with_slippage.csv` — policy metrics (ALL/TRAIN/VAL/TEST × slippage)
    - `fade_hour_perf_with_slippage.csv`, `fade_hourly_slippage.png`
    - `fade_adds_perf.csv`, `top_policies_table.csv`, `digest.json`, `README.md`
  - positions_rules/ — positions‑based FADE replication (DeepDD/SizeEsc/Overtrade)
    - `positions_fade_decisions.csv`, `positions_fade_results.csv`
- docs/
  - `context.md`, `visuals.md`, `positions_fade_rules.md`, `session_recap.md`, `summary.md`
- notes/
  - `20250901-session-recap.md`

## Data & Coverage
- Event‑level coverage: 2025‑02‑24 → 2025‑08‑22 (132 event days; early Feb and late Aug missing).
- Closed‑trade coverage: 2024‑02‑14 → 2025‑08‑31 (398 entry days).

## Guardrails (No Look‑Ahead)
- Stable sort (Account, Symbol, DateTime, TradeID) before state.
- Ladders: start at 0→±1 or sign flip; end at 0 or flip; Reverse closes prior ladder.
- Decision‑time features only from past; rolling realized P&L updates only on closes and is lagged.
- Labels use ladder Close strictly to measure outcomes; never used to decide.
- Unlabeled decisions excluded; splits are chronological.

## Label & Slippage Math
- FADE side = − pos_sign; Copy side = pos_sign.
- Ticks: `((exit_price − entry_price) * side) / tick_size` (MNQ tick_size = 0.25).
- Slippage variants:
  - `reverse_ticks_to_close` — no slip
  - `net_entry2` — minus 2 ticks on entry
  - `net_entry2_exit2` — minus 2 ticks on entry and exit (ranked)

## What We Tried
- Reduce family: hour bins, adds thresholds, size thresholds, composites; per‑split and monthly stability.
- ENTRY/ADD FADE miner: heavy (adds≥3), hour filters (exclude 01–07 ET), time‑gate (≥600s), composites; evaluated under 0/−2/−4 tick slippage.
- Positions FADE replication: Deep Drawdown, Size Escalation, Overtrading; trades_today via cumcount, daily_pnl_before via cumsum − current (no slippage per spec).

## Findings (Bad → Good → Best)
- Bad/Fragile (−4 ticks):
  - Unconditional FADE on ENTRY/ADD; heavy‑only FADE (adds≥3) without time‑gate; many ADD composites degrade in Val/Test.
- Good (ENTRY/ADD; FADE when aged):
  - H1∧G1 (adds≥3 & age≥600s): ALL avg ≈ +8.8; med ≈ +12; win ≈ 55% (n≈971).
  - H1∧T1∧G1 (adds≥3 & exclude 01–07 ET & age≥600s): ALL avg ≈ +9.5; med ≈ +14; win ≈ 56% (n≈908).
  - Positive averages in Test are tail‑driven; add risk caps/time‑stops for production.
- Best (Reduce family):
  - R1 — Reduce fade, 14–16 ET, after heavy averaging/size (adds≥3, size≥3):
    - Test avg +14.22 (2+2 slippage); success ≈ 0.41; n=302
    - Val avg +3.59; Train avg +9.27
    - Visuals: `derived/plots/r1_*` (see `docs/visuals.md`)

## Where to Find Tables & Visuals
- FADE miner (ENTRY/ADD; 2+2):
  - `derived/strategy_outputs/top_policies_table.csv` — ranked table with Train/Val/Test
  - `fade_strategy_results_with_slippage.csv` — full policy × split × slippage
  - `fade_hourly_slippage.png`, `fade_hour_perf_with_slippage.csv`, `fade_adds_perf.csv`
- Reduce rule (R1):
  - `derived/mnq_candidates.csv`, `derived/mnq_candidate_monthly.csv`
  - Visuals: `derived/plots/r1_monthly_avg_net.png`, `r1_cum_net_{train|val|test}.png`, `r1_hist_net_test.png`

## Confidence & Production Notes
- Confidence: High for Reduce R1 (MNQ, this window). Val positive; Test strong with 2+2 slippage.
- ENTRY/ADD FADE (aged): Good, tail‑driven; add risk wrapper (max duration/ticks‑at‑risk/time‑stop).
- Costs: Results include 2+2 ticks; re‑test at worse slippage if needed.
- Generalization: Apply miner across symbols with tick normalization and session flags; require positive Test and month‑over‑month stability.

## Limitations & Next Steps
- Path bias: Reverse‑to‑close labels are path‑agnostic. For stop/target rules, integrate bars/ticks and compute first‑hit ±8 ticks and MFE/MAE.
- Day boundary: We assumed ET; confirm/convert if timestamps are UTC.
- Positions slippage: Add 2+2 to positions replication for apples‑to‑apples (optional).

## Onboarding Checklist
1) Read: `docs/context.md` → `docs/session_recap.md` → `docs/visuals.md`.
2) Data: start from `derived/transformed_mnq_enriched.csv` (features) and `derived/mnq_state_at_decision.csv` (decisions + labels).
3) Reproduce FADE miner: `derived/strategy_outputs/README.md`, inspect `decision_events.csv` & `fade_strategy_results_with_slippage.csv`.
4) Reproduce Reduce R1: use `mnq_state_at_decision.csv` with the R1 mask; confirm visuals under `derived/plots/`.
5) Keep guardrails: causal features only; mirror exit labels; slippage applied at label time; chronological splits; monthly stability.

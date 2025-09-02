# MNQ Strategy Mining — Session Recap (Leak‑Free, Slippage‑Aware)

This is the canonical recap for this working session. It mirrors docs/session_recap.md so future work starts here.

See also: docs/session_recap.md (same content) and docs/visuals.md for charts.

## Quick Map (folders and artifacts)
- Event‑level FADE miner outputs (ENTRY/ADD; 2+2 slippage):
  - decision_events.csv — derived/strategy_outputs/decision_events.csv
  - fade_strategy_results_with_slippage.csv — derived/strategy_outputs/
  - fade_hour_perf_with_slippage.csv — derived/strategy_outputs/
  - fade_hourly_slippage.png — derived/strategy_outputs/
  - fade_adds_perf.csv — derived/strategy_outputs/
  - top_policies_table.csv — derived/strategy_outputs/
  - digest.json — derived/strategy_outputs/
  - README.md — derived/strategy_outputs/
- Reduce rule (best overall; separate analysis):
  - Decision dataset — derived/mnq_state_at_decision.csv
  - Candidates/tables — derived/mnq_candidates.csv, mnq_candidate_monthly.csv, mnq_candidate_overlap.csv
  - Visuals — derived/plots/r1_* (indexed in docs/visuals.md)
- Positions‑based rules replication (closed trades; no slippage per spec):
  - decisions — derived/positions_rules/positions_fade_decisions.csv
  - results — derived/positions_rules/positions_fade_results.csv
  - spec/results doc — docs/positions_fade_rules.md

## Findings (bad → good → best)
- Bad/fragile under −4 ticks slippage: Unconditional FADE (ENTRY/ADD), heavy‑only FADE (adds≥3), many ADD composites.
- Good (FADE only when aged): H1∧G1 (adds≥3 & time_since_entry≥10m) avg ≈ +8.8 ticks (ALL), median ≈ +12, win ≈ 55%; H1∧T1∧G1 ≈ +9.5.
- Best (Reduce late afternoon after heavy averaging/size): R1 — Test avg +14.22 ticks; Val +3.59; Train +9.27.

## Guardrails (no look‑ahead)
- Stable sort before state: Account, Symbol, DateTime, TradeID.
- Decision features from past only; labels use ladder final Close strictly for outcome.
- Unlabeled decisions excluded; chronological Train/Val/Test.

## Next Steps (optional)
- Add 2+2 slippage to positions rules; add visuals.
- Integrate bar/tick data for first‑hit ±8 ticks; re‑score.


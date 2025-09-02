# MNQ Reverse-to-Close Backtests (Leak-Free, 2+2 tick slippage)

Date: 2025-09-01
Scope: working/transformed_mnq.csv (event-level MNQ). Decision = reverse at ENTRY/ADD/REDUCE price; Exit = trader's final ladder close. Net ticks = reverse-to-close − 4 ticks. Success = net ≥ 8 ticks (12 gross).
Splits: Train (2025-03..06), Val (2025-07), Test (2025-08-01..22). Early Feb and late Aug gaps excluded.

Key Artifacts
- derived/transformed_mnq_enriched.csv — causal event features (no lookahead)
- derived/mnq_state_at_decision.csv — decision-level features + labels
- derived/mnq_rules_splits.csv — simple rules per split
- derived/mnq_rules_splits_v2.csv — composite rules per split
- derived/mnq_rules_grid_add.csv — ADD filter grid (adds/size/heat/timing/activity/hour)
- derived/mnq_rules_grid_reduce.csv — REDUCE filter grid
- derived/mnq_rule_reduce_1416_adds3_size3_monthly.csv — monthly for a top REDUCE candidate

Behavioral Theses
- Averaging down: adds under heat, growing size, and late timing reflect stress; fading these moments can work, but instability is common.
- Capitulation exits: reduces after heavy averaging—especially late afternoon—can be systematically faded.
- Overtrading days: high intra-day entry counts correlate with poorer discipline.

Findings Summary (net ticks after slippage)
- Baselines underperform: ALL_ENTRY avg_net ~ -1.8; ALL_ADD ~ -0.8; ALL_REDUCE ~ +3.8 (Train stronger; OOS degrades).
- ADD late/heat composites look strong IS but often flip OOS (e.g., ADD_TSE_GE120: Train +10.99; Val -8.50; Test -2.96).
- Promising: REDUCE in 14–16 ET after heavy adds/size.
  - adds≥3, size≥3, hour 14–16: Test avg_net +14.22; success ~0.41 (n=302).
  - Monthly: Feb +15.38; May +12.38; Aug +14.22; (Val month Jul: +3.59). See CSV.
- Activity filters (e.g., trades_so_far_today ≥ 15) help modestly; stability still mixed.

Interpretation
- Fading late-afternoon reduces after significant ladder build is the most robust behavioral edge so far, consistent with traders exiting under pressure.
- Fading late adds alone is too unstable across months; needs stricter context or may require path-based labels (first-hit ±8 ticks) to be viable.

Limitations / Next Needs
- Labels are reverse-to-close only. For true stop/target logic (±8), need market bars to compute first-hit and MFE/MAE.
- Plan metadata would enable distance-to-drawdown/target features (likely predictive near limits).
- Optional: FIFO/LIFO policy if we want leg-level realized P&L at reduces.

Next Steps
1) Lock candidate REDUCE rule family:
   - Base: decision_type=REDUCE AND adds_so_far≥3 AND max_abs_qty_so_far≥3 AND hour_of_day∈[14,16].
   - Explore adding trades_so_far_today≥10–15 and excludes on weak months.
   - Validate per-month stability; ensure Test holds ≥ +8 avg_net with adequate n.
2) Bar data integration for first-hit labels (±8 ticks), then re-score candidates. Expect more stability.
3) Add plan metadata and test distance-to-drawdown/target features.
4) Build a small, diversified basket prioritizing rules with stable OOS and low cross-correlation.

Notes
- All features are causal/lagged; no lookahead.
- All code paths write to derived/ and notes/; original/ is untouched.

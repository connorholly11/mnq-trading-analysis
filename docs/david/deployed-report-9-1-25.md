## 0) Executive Overview

- **Deployed systems:** three “switchboard” strategies (A/B/C) that select and trade *buckets* of events defined by thresholds and holding-time windows. Rebalanced **bi-weekly**.
- **Portfolio-level summary (combined A+B+C):** **Trades=2,001**, **Total=11,022 pts**, **Avg=5.508 pts/trade**, **MaxDD(trade)=2,024 pts**, **MaxDD(day)=1,687 pts**.
- **7-day MC expectation:** **E[PnL]=221 pts** with **95% CI [−1,082, +1,521]**; week-1 live for Strategy C ≈ **+260 pts** (some trades missed due to Volumetrica new-account bug). Forward results expected to be **slightly worse** than report because selections favored strong IS settings.
- **Correlation of drawdowns:** Strategy A vs B daily DD correlation **0.66**; Strategy C nearly uncorrelated with A and somewhat high with B. Copy-trader ideas may further reduce correlation.

---

## 1) Shared Concepts & Notation

- **Buckets:** subsets of trades formed by a threshold (e.g., combined/unrealized PnL or price_diff) × a **holding-time window** ∈ {None, 5, 10, 15, 30, 45, 60 minutes}. Each live-period event is **claimed once** per active bucket universe.
- **Rebalance cadence:** **every 2 weeks** (bi-weekly), with retraining/selection and then fixed trading until next rebalance.
- **Lower-Confidence Bound (LCB):** LCB=x−z⋅s/n\text{LCB} = x - z \cdot s/\sqrt{n}LCB=x−z⋅s/n, where x=x=x= mean PnL, s=s=s= stdev, n=n=n= sample size, z=z=z= normal quantile. **z=2.33** (98th percentile) used for conservative estimates. Chosen over penalized-mean to avoid hardcoding a minimum-trades threshold.

---

## 2) Strategy A — Unrealized & Combined PnL, 60-Day Rolling Window, Bi-Weekly Rebalance

**Concept.** Expanding-history switchboard over the last **60 days**, bucketing by **combined** and **unrealized** PnL; at each rebalance select the **top 2 buckets by LCB of average PnL**, **subject to min per-trade ≥ 0 pts** over the last 60 days (i.e., unprofitable buckets in that window cannot be picked). **z=2.33.**

**Why LCB?** Performs on par with penalized mean but self-scales without hard minimum-count hyperparameters.

**Backtest results.**

- **In-sample:** **657 trades**, **3,869 pts**, **5.89 pts/trade**.
- **Out-of-sample:** **183 trades**, **1,105 pts**, **6.04 pts/trade**.
- **Observation:** among top-5 parameter sets, all profitable IS & OS; more buckets ↑ total PnL but ↓ average per trade somewhat.

**LLM-Executable Rules (A).**

1. Compute 60-day stats for all (combined × unrealized × windows).
2. Filter buckets with **avg < 0 pts** (60-day).
3. Score by **LCB(x,s,n; z=2.33)**; **select top-2** buckets.
4. During the next 2 weeks, **take each eligible event once**.

*(Figures referenced: “Top LCB parameters” and “avg trade/number of trades,” plus “Results for the selected LCB system.”)*

---

## 3) Strategy B — Combined PnL with “Drop-Best-Day” Filter, Bi-Weekly

**Concept.** At each rebalance, form buckets by **combined PnL thresholds** ∈ {0, −100, −200, …, −1000} × **windows** ∈ {None, 5, 10, 15, 30, 45, 60}. For each bucket’s full history up to the rebalance date:

- **Drop its single most profitable day** (mitigates outlier skew seen in price_diff strategies).
- Require avg PnL ≥ a target **T ∈ {3.5, 4.0, 4.5, 5.0}**.
- For each T, pick **TOP_K=1** bucket with **max total PnL**.
- Live universe = union of up to **4** selected buckets; each event **claimed once**.

**Walk-forward & selection notes.**

- Bi-weekly selection showed the **best average points**; all checked settings were profitable.
- Increasing number of strategies ↑ total points but did **not** reliably ↑ average points → **one** per target used.
- Curve shown is **walk-forward**: retrain every 2 weeks, trade next 2 weeks; **no mid-period turn-offs** (only replacement at next rebalance).

**Backtest results (B).** **1,500 trades**, **7,298 pts**, **4.9 pts/trade**, **max daily DD 1,485 pts**.

**LLM-Executable Rules (B).**

1. Build grid (threshold × window).
2. **Drop best day** per bucket; compute avg PnL.
3. For each target **T ∈ {3.5, 4.0, 4.5, 5.0}**, among buckets with avg ≥ T choose **one** with **max total PnL**.
4. Union selected (≤4); **claim each event once** until next rebalance.

*(Figures referenced: “Gridsearch results” and “Performance of strategy B.”)*

---

## 4) Strategy C — “Price-Diff” Switchboard, 60-Day Look-Back, Bi-Weekly

**Concept.** Buckets by **price_diff thresholds** ∈ {0, −2, −4, …, −40} × **windows** ∈ {None, 5, 10, …, 60}. Every two weeks, score each bucket over the **prior 60 calendar days** by **average post-slippage PnL** **only if** it had **≥ 150 trades** in that window. Buckets with **mean ≥ 4 pts/trade** are ranked by mean; **top 5** are activated. **Risk-off:** if a bucket’s drawdown exceeds its previous **historical max bucket DD**, **deactivate immediately** until next rebalance.

**Caution/robustness.** First deployed system; appears **over-optimized** vs A/B. Harmless to run on sim; consider re-building using the **$-profit** methodology to **simplify**. Despite concerns, **all considered settings were profitable after slippage**. Profits often cluster in **few high-volatility days**.

**Walk-forward results (C).** **639 trades**, **6,331 pts** (≈ **9.91 pts/trade**), **MaxDD(trade)=1,054**, **MaxDD(day)=793**. Strong per-trade returns with moderate DD in a live-like setting; still highest risk of non-robustness.

**LLM-Executable Rules (C).**

1. From last 60 days, keep buckets with **≥150 trades**.
2. Filter **mean ≥ 4 pts**; rank by **mean post-slippage**; **select top-5**.
3. During live period, **take each qualifying trade once**.
4. **Kill-switch:** **deactivate** if bucket breaches its **historical max DD**; stay off until next rebalance.

*(Figure referenced: “Strategy C performance.”)*

---

## 5) Portfolio Behavior, Correlations & Expectations

- **Combined portfolio stats:** **Trades=2,001; Total=11,022; Avg=5.508; MaxDD(tr)=2,024; MaxDD(day)=1,687.**
- **Correlations:** daily DD(A,B)=**0.66**; C ~uncorrelated with A, somewhat high with B. Copy-trader style systems might offer **uncorrelated/negative** drawdowns.
- **Monte-Carlo (7-day):** **E=221**, **95% CI [−1,082, +1,521]**; deployed week-1 of C ≈ **+260** (not fully recorded due to account bug). Forward expectation **slightly worse** than reported due to IS-strong selections.

*(Figures referenced: combined portfolio, correlation of daily returns, correlation of daily drawdowns.)*

---

## 6) Data Hygiene & Practical Notes

- **$-profit strategies data filter:** only **accounts > 100k** were retained; dropping **<100k** removed **~20%** of trades with **~0 avg**, i.e., non-contributors. Rationale: larger “pad” before breach allows larger losses, shaping behavior/profit.
- **Side symmetry:** long vs short **perform similarly**; no strong side bias.
- **Design arbitrariness:** many choices are **not unique** or proven optimal. Selected for **least fragility** at the time (high avg pts, low sensitivity to small param changes, large trade counts). **Let run 2–4 weeks, then reevaluate.** If live slippage remains low, consider **lower-avg but higher total-points** settings (deployed weren’t the absolute IS max after 1pt RT slippage; we prioritized avg points).

---

## 7) Future Ideas (Diversification & Structure)

- **Within-position trade-order variants:** force systems to trade **only the 1st/2nd/3rd… trade within a position**. Each variant shows strong performance and reduces overlap (positions can still overlap, so some correlation remains).
- **Copy-trader (profit-following) variant:** reversing the fade-deep-loss logic (copy positions with **high realized & unrealized PnL**) also works and may provide **uncorrelated** drawdowns.

*(Figures referenced: “avg points & total points when dropping first X trades,” “results for copying positions in profit.”)*

---

## 8) LLM Checklists (Prompts)

**Rebalance (every 14 days)**

1. Recompute last-60-day bucket stats (per strategy spec).
2. Apply filters:
    - **A:** avg ≥ 0; score **LCB(z=2.33)**; **pick top-2**.
    - **B:** **drop best day**; enforce **avg ≥ {3.5,4.0,4.5,5.0}**; per target **pick 1** with max **total PnL**; **union**.
    - **C:** **≥150 trades**, **mean ≥ 4**; rank by **mean post-slippage**; **pick top-5**.
3. Output **active bucket list** (per strategy) + **C kill-switch thresholds** (historical max bucket DD).
4. Log diagnostics: counts, mean/stdev/LCB, total pts, historical & current bucket DDs.

**Intraday Live (execution)**

- On each new event: if it falls into an **active bucket** and hasn’t been claimed this period, **take it once**.
- **C risk:** recompute bucket equity; if **DD > historical max**, **deactivate** C-bucket immediately and flag.

---

## 9) Structured Config (JSON examples)

**Strategy A.**

```json
{
  "name": "A",
  "lookback_days": 60,
  "features": ["combined_pnl", "unrealized_pnl"],
  "score": "LCB",
  "z": 2.33,
  "min_avg_pts_last_60d": 0.0,
  "select_top_k": 2,
  "rebalance_days": 14,
  "claim_once_per_event": true}

```

**Strategy B.**

```json
{
  "name": "B",
  "thresholds_combined_pnl": [0,-100,-200,-300,-400,-500,-600,-700,-800,-900,-1000],
  "time_since_position_open_min": [null,5,10,15,30,45,60],
  "preprocess": "drop_best_day",
  "targets_min_avg_pts": [3.5,4.0,4.5,5.0],
  "per_target_top_k": 1,
  "union_mode": "combine_selected",
  "rebalance_days": 14,
  "claim_once_per_event": true}

```

**Strategy C.**

```json
{
  "name": "C",
  "thresholds_price_diff": [0,-2,-4,-6,-8,-10,-12,-14,-16,-18,-20,-22,-24,-26,-28,-30,-32,-34,-36,-38,-40],
  "time_since_position_open_min": [null,5,10,15,30,45,60],
  "lookback_days": 60,
  "min_trades_in_window": 150,
  "min_mean_pts": 4.0,
  "rank_metric": "mean_post_slippage",
  "select_top_k": 5,
  "kill_switch": "deactivate_on_new_max_bucket_dd",
  "rebalance_days": 14,
  "claim_once_per_event": true}

```

**Portfolio Roll-up.**

```json
{
  "portfolio_stats": {
    "trades": 2001,
    "total_pts": 11022,
    "avg_pts_per_trade": 5.508,
    "max_dd_trade": 2024,
    "max_dd_day": 1687
  },
  "correlations": {
    "dd_corr_A_B": 0.66,
    "C_vs_A": "near_zero",
    "C_vs_B": "somewhat_high"
  },
  "expectations_7d": {
    "mc_mean": 221,
    "mc_95ci": [-1082, 1521]
  }
}

```

---

## 10) Ops Checklist (Notion To-Dos)

- [ ]  **Rebalance now** (A/B/C) and publish the **active bucket list** for the next 14 days.
- [ ]  Export diagnostics for each active bucket: **n, mean, stdev, LCB (A), total pts, historical max DD, current DD**.
- [ ]  **Enable C kill-switch**: alert & auto-deactivate on **new max bucket DD**.
- [ ]  **Weekly MC refresh**: recompute **E[PnL]** and **95% CI**; log realized vs expected.
- [ ]  **Slippage audit** vs assumptions; if low, consider **higher-volume, lower-avg** settings next rotation.
- [ ]  **Data filter check** for $-profit pipelines (only >100k accounts; confirm ~20% low-value trades removed).

---

## 11) Plain-English TL;DR (for teammates)

- **A:** Robust selector using **LCB** over 60 days; **top-2** profitable buckets (avg ≥0) every 2 weeks. Strong IS/OS; trades per rebalance moderate.
- **B:** Combined-PnL buckets; **drop best day**; enforce **avg ≥ {3.5–5.0}**; pick **one** per target; union them. Most stable **avg pts** among variants.
- **C:** High-octane price_diff with **≥150 trades**, **mean ≥4**, **top-5**; **kill-switch** on new max bucket DD. Best per-trade returns but most over-fit risk; keep tight controls.
- **Together:** 2,001 trades, 11,022 pts; drawdowns controlled; expect **lower** forward than backtest; explore **copy-trader** and **trade-order** variants for diversification.
*A meta-analysis of what we explored, what worked, what failed, and what remains untested — rewritten for Notion from “STRATEGIC_RESEARCH_OVERVIEW.md”.*

---

## At a Glance

- **Core edge:** Human stress response under financial pressure > technical patterns or complex models.
- **Best methods:** Simple behavioral rules (2–3 parameters), especially **drawdown + activity** metrics.
- **Dead ends:** temporal patterns, technical indicators, copying “winners.”
- **Guiding principle:** **Simplicity beats complexity; behavior beats technicals; volume beats per-trade edge.**
- **Data scope:** 63,963 trades, 500+ strategy attempts, 33+ sessions.

---

## The Research Landscape

### The Core Discovery That Changed Everything

After 500+ attempts across 33+ sessions, the most reliable edge was **detecting when traders crack under stress** and **fading those moments**. We started complex, failed, simplified radically, and found that **the simplest behavioral patterns won**.

---

## Research Venues We Explored

### 1) Behavioral Psychology Approaches

**What we tried**

- **Drawdown-based strategies** — *MAJOR SUCCESS*
    - Absolute drawdown from peak (Champion strategy)
    - Rolling window drawdowns (Volume King)
    - Distance to account termination
    - Drawdown acceleration
- **Activity / Overtrading patterns** — *SUCCESS*
    - Trades/day thresholds, trade clustering, size escalation, rapid-fire detection
- **Tilt detection** — *PARTIAL SUCCESS*
    - Revenge trades after losses, doubling patterns, compressed time-between-trades
- **Recovery / Comeback attempts** — *FAILED*
    - First win after losing streak, “make it back” patterns, recovery trajectories

**Why it worked**

Humans under stress are predictably irrational. Right **stress metrics** (drawdown + activity) and **round-number thresholds** (e.g., $1,000) captured the edge.

---

### 2) Market Microstructure Approaches

**What we tried**

- **Price movement patterns** — *MIXED* (e.g., price-diff thresholds −15 to −20 had some signal)
- **Volume / Liquidity patterns** — *MOSTLY FAILED*
- **Time-based microstructure** — *FAILED* (open/close, lunch, transitions)

**Why it mostly failed**

We see **executed trades**, not depth-of-book. Lacking spreads & order flow limited microstructure insights.

---

### 3) Statistical / Quantitative Approaches

**What we tried**

- **Streak analysis** — *FAILED when naïve; MIXED when careful* (early forward-looking bias)
- **Rolling statistics** — *BREAKTHROUGH* (rolling drawdowns, P&L windows)
- **Correlation / Clustering** — *LIMITED* (cross-account correlations, pattern similarity)

**Key learning**

Simple **3/5/10-trade rolling windows** captured recency effects cleanly; added complexity = added noise.

---

### 4) Machine Learning Approaches

**What we tried**

- **Traditional ML** — *DISAPPOINTING* (RF overfit; GBM marginal; SVM slow/weak; Logistic too simple)
- **Deep Learning** — *FAILED* (NN, LSTM overfit, no gain vs. simple rules)
- **Feature engineering** — *MIXED* (100+ features mostly noisy; occasional interaction value)

**Why ML failed**

With **63,963 rows** and high noise, models **overfit**; a **2-parameter champion** beat all sophisticated models.

---

### 5) Game Theory / Strategic Approaches

**What we tried**

- **Copy vs. Fade** — *CRITICAL INSIGHT*: **FADE > COPY**
- **Multi-agent modeling** — *OVERCOMPLICATED* (no benefit)

**Key discovery**

Bet **against emotional extremes**; fading desperation outperformed following recent success.

---

### 6) Temporal / Seasonal Approaches

**What we tried**

- **Calendar effects** — *UNSTABLE* (DOW, month-end, holidays)
- **Intraday patterns** — *INCONSISTENT*
- **Account lifecycle** — *SOME INSIGHTS* (selection bias caveats)

**Why temporal failed**

Regimes shift fast; what works in January fails by March. **Behavioral** patterns were more stable.

---

## Research Venues We Didn’t Explore (Yet)

1. **Social / Network effects:** contagion, herding, peer pressure (limited interaction data).
2. **External data integration:** news, econ calendar, SPY/VIX, sentiment (no external feeds).
3. **Advanced position dynamics:** scaling in/out, pyramids, duration, SL/TP behavior (limited detail).
4. **Alternative risk metrics:** VaR/CVaR, risk-adjusted optimizations, Kelly (deprioritized for simplicity).
5. **Regime detection:** volatility/trend regimes (requires longer series).

---

## Meta-Learnings: The Philosophy of What Works

### The Hierarchy of Edge

- **Tier 1 — Human psychology (4+ pts):** stress (drawdown + overtrading), round-number breaks, recency bias, desperation.
- **Tier 2 — Market mechanics (1–3 pts):** price moves, position dynamics, timing, volume.
- **Tier 3 — Complex patterns (0–1 pt):** correlations, ML predictions, multi-factor, temporal.

### The Simplicity Principle

Edge **inversely correlates** with complexity.

- 2 params → **~4.08 pts** (Champion)
- 3–4 params → 2–3 pts
- 5–10 params → 1–2 pts
- 20+ params → <1 pt
    
    **Why:** Simple captures fundamentals; complex fits noise.
    

### The Volume–Edge Tradeoff

```
High Edge + Low Volume   = Mediocre Total
Low Edge  + High Volume  = Superior Total

```

With realistic costs (0.5–1.5 pts), **volume strategies dominate**.

### The Stability Paradox

Best strategies show **moderate stability (50–80%)**, not perfection. 100% is often small-n, lucky inefficiency, or not truly behavioral.

### Discovery Timeline

Excitement → Reality → Desperation → **Breakthrough (simplify)** → Refinement → Acceptance (**simple is optimal**).

---

## Strategic Insights for Future Research

### High-Potential Unexplored Areas

1. **Cross-account contagion:** do failures cascade?
2. **Position lifecycle:** entry→exit journey patterns.
3. **Adaptive thresholds:** parameters that flex with market state.
4. **Portfolio weighting:** combine uncorrelated strategies optimally.

### Refinements Worth Testing

- Time-based filters (reduce risk in specific hours)
- Volatility scaling (thresholds by vol)
- Account-size normalization
- Risk parity across strategies

### Confirmed Dead Ends

- “More complex ML,” temporal patterns, copying winners, generic technical indicators, parameter bloat.
- Philosophically: chasing perfection, over-regularizing vs. simplifying, feature-sprawl, “ensemble everything.”

---

## The Ultimate Framework (Playbook)

1. **Identify Stress**
    
    Drawdown (absolute/rolling), activity level, speed of deterioration, distance to termination.
    
2. **Find Breaking Points**
    
    Round-number thresholds, psych barriers, activity spikes, rapid changes.
    
3. **Fade the Breakdown**
    
    Systematically trade against emotional decisions.
    
4. **Manage the Portfolio**
    
    Combine uncorrelated strategies, cost-aware sizing, monitor stability, **accept imperfection**.
    

---

## Conclusion

- **Markets don’t have patterns—people do.** The profitable ones are simple human stress behaviors.
- **More data/complexity ≠ more edge.** The first good simple solution can be optimal.
- **Real edge:** be systematic where others are emotional; profit where discipline breaks.
- **Operational lesson:** stop over-optimizing; start executing and monitoring.

---

## The Bottom Line (Checklist)

- ✅ Use simple behavioral rules (2–3 params).
- ✅ Favor volume with realistic costs over max points/trade.
- ✅ Fade emotional extremes; don’t copy recent “winners.”
- ❌ Don’t chase complex ML/temporal gimmicks.
- 🔭 Next: explore contagion, lifecycle, adaptive thresholds, and portfolio construction.
## Quick Start

### 🎯 Key Concepts

- One **row = one trade operation** (not a whole position).
- Trades are **grouped into positions** via `PositionID_ignore`.
- Columns with the suffix **`_ignore` are excluded from ML features**, but many are still safe for analysis.
- **Position-outcome data** only exists **after the position closes**.

### 📊 Data Hierarchy

```
User_ignore (e.g., "7500998@traders_launch.com")
└── Account_ignore (e.g., 12345)
    └── PositionID_ignore (e.g., 67890)
        ├── Trade 1: Operation='Open'
        ├── Trade 2: Operation='Increase' (optional)
        ├── Trade 3: Operation='Increase' (optional)
        └── Trade 4: Operation='Close'

```

**Safe anytime:** `Account_ignore`, `User_ignore`, `DateTime_ignore`, `PositionID_ignore`, and all columns **without** `_ignore`/`_target`.

**Only after close:** `Position Points_ignore`, `Position NetPl_ignore`, `exit_time_ignore`, `trade_duration_ignore`, etc.

---

## ⚠️ CRITICAL: Forward-Looking Data

> Never use _target columns (e.g., entry_to_exit_price_target) or position-outcome _ignore columns for decision-time features.
> 
> 
> These are filled **retroactively** for **all rows** in a position once it closes. Even `.shift()` does **not** make them safe.
> 

### When Data Appears Along the Timeline

- **T1: Open** → Real-time: Balance, Operation, Side, distance_to_drawdown ✅; Targets ❌
- **T2: Increase** → Real-time updates ✅; Targets ❌
- **T3: Close** → Now targets + position outcomes are populated for **all** rows ⚠️

**Wrong (leaks future):**

```python
# Still uses the future exit price (unsafe, even with shift)
df['prev_win'] = df['entry_to_exit_price_target'].shift(1) > 0
df['current_pl'] = df['entry_to_exit_price_target'] * df['Side'].map({'long': 1, 'short': -1})

```

**Right (safe):**

```python
closed = df[df['Operation'] == 'Close'].copy()
closed['won'] = closed['Position Points_ignore'] > 0
last_closed_by_acct = closed.groupby('Account_ignore').last()['won']
df['had_previous_win'] = df['Account_ignore'].map(last_closed_by_acct).fillna(False)

```

Slippage assumption (round trip): **1 point** → realized payoff = target − 1.

---

## Contents

1. Available Datasets
2. Prop Firm Account Structure
3. Data Schema Overview
4. Payoff Targets
5. Validation Design
6. Modeling Task
7. Column Naming Convention
8. Core Trading Columns
9. Time-Related Columns
10. Position Management Columns
11. Performance Metrics
12. Account Management
13. Technical Indicators
14. Streak Features
15. Rolling Window Features
16. Session Analysis
17. Strategy Flags
18. Additional Notes

---

## 1) Available Datasets

- **`mnq_trades_with_user_step5.csv`** — All accounts across all phases (Phase 1, Phase 2, Live).
- **`tdl_filtered_trades_Phase2_Traders_100k.csv`** — Only Phase 2, 100k accounts.

---

## 2) Prop Firm Account Structure

### Phases

1. **Phase 1** → initial eval
2. **Phase 2** → secondary eval
3. **Live** → funded accounts

### Rules

- **Entry cost:** traders pay for each new account (unless they passed prior).
- **Pass:** **`distance_to_target ≤ 0`**.
- **Fail:** **`distance_to_drawdown ≤ 0`**.
- **Progression:** Phase 1 → Phase 2 → Live.
    
    *(Phase labels aren’t in CSV; they’re derived via filtering.)*
    

---

## 3) Data Schema Overview

- **Row = Trade operation** (`Open`, `Increase`, `Decrease`, `Close`).
- **Position** groups trades by `PositionID_ignore`: exactly one `Open` and one `Close`.
- **Account Hierarchy:** User → Account → Position → Trade.

### `_ignore` Timing Categories

- **Real-time safe:** `Account_ignore`, `User_ignore`, `DateTime_ignore`, `PositionID_ignore`, `Price_ignore`.
- **Position-outcome (retroactive after `Close`):** `Position Points_ignore`, `Position NetPl_ignore`, `Entry to exit points_ignore`, `exit_time_ignore`, `trade_duration_ignore`, `Position shares traded_ignore`.
- **Never safe as features:** any `_target` (e.g., `entry_to_exit_price_target`).
- **Auto-excluded from ML:** raw date columns (e.g., `date_ignore`).

---

## 4) Payoff Targets (For Evaluation Only)

| Strategy Label | Act On (Row Filter) | Column (Read After Close/Filter) | Payoff Sign if Fading | ⚠️ Notes |
| --- | --- | --- | --- | --- |
| Whole-position | Only `Open` | `Position Points_ignore` | × −1 | For final P&L calc only |
| Entry→Exit | Only `Open` | `Entry to exit points_ignore` | × −1 | Final calc only |
| Trade-level | Any row except `Close` | `entry_to_exit_price_target` | × −1 (Close rows=0) | **Never** as features |

**Slippage:** round-trip = **1 point** → realized payoff = target − 1.

---

## 5) Validation Design

### No-Peeking Rules

1. **Live decision features:** use columns **without** `_ignore`/`_target`.
2. **Historical discovery:** may use safe `_ignore` anytime; use position-outcome columns **only** on **closed** positions.
3. Question to ask: **“Could I know this at decision time?”**

### Splitting

- Split by **`PositionID_ignore`** (not by calendar date) to avoid rising activity bias.
- Suggested: **60% IS → 20% OOS → 20% hold-out**, in chronological position order.
- Target: **≥ 4 points/trade after slippage**.

---

## 6) Modeling Task

**Goal:** find filters/ML models that choose subsets to **copy or fade** with mean ≥ **4 points**.

**Steps:** pick strategy type → build with allowed features → report IS/OOS/Hold-out → explain drivers.

**Options:** Copy (sign unchanged) vs. Fade (× −1).

---

## 7) Column Naming Convention

- `_ignore` = excluded from ML features; **timing differs** (some real-time, some retroactive).
- `_target` = **future info** → never use in features.
- Columns without `_ignore` are generally safe at decision time (confirm timing).

---

## 8) Core Trading Columns

- **`DateTime_ignore`** *(datetime)* — trade timestamp (excluded from ML).
- **`Account_ignore`** *(int)* — account ID.
- **`User_ignore`** *(str/email)* — user identifier.
- **`Qta`** *(int)* — contracts this operation (+entry, −exit).
- **`Price_ignore`** *(float)* — execution price.
- **`Operation`** *(str)* — `Open`/`Increase`/`Decrease`/`Close`.
- **`Side`** *(str)* — `long`/`short`.

---

## 9) Time-Related Columns

- **`exit_time_ignore`** *(datetime)* — **retroactive** close time (same for position).
- **`trade_duration_ignore`** *(seconds)* — **retroactive** duration (same for position).
- **`hour_of_day`** *(0–23)*, **`weekday`** *(0–6)*.
- **`time_since_last_trade`** *(seconds)*.
- **`date_ignore`** *(date)* — auto-excluded from ML.
- **`min_from_open`** *(int)* — mins since RTH open (9:30 ET; negative = pre-market).
- **`log_time_since_entry`** *(float)* — log seconds since entry.

---

## 10) Position Management Columns

- **`PositionID_ignore`** *(int)* — position identifier; all ops share it; exactly one `Open` & one `Close`.
- **`PositionQuantity`** *(int)* — size after this operation.
- **`Position NetPl_ignore`** *(float)* — **retroactive** position P&L ($).
- **`Position shares traded_ignore`** *(float)* — **retroactive** total round-trip contracts (∑|Qta| / 2).
- **`Position Points_ignore`** *(float)* — **retroactive** P&L in MNQ points.
- **`Entry to exit points_ignore`** *(float)* — **retroactive** entry→exit move (direction-adjusted).

---

## 11) Performance Metrics

- **`PL`** *(float)* — P&L for this operation.
- **`NetPl`** *(float)* — cumulative P&L up to this operation.
- **`Balance`** *(float)* — account balance after this operation.
- **`entry_to_exit_price_target`** *(float)* — **future** exit price distance (direction-adjusted) → **for evaluation only; never as a feature**.
- **`price_diff`** *(float)* — move from entry to current price (direction-adjusted).
- **`operation_count`** *(int)* — 1…n within position.
- **`pl_per_contract`**, **`pl_pc_last`** *(float)*.
- **`pct_to_dd_line`** *(float)* = `distance_to_drawdown / drawdown_limit`.

---

## 12) Account Management

- **`account_size`** *(“100k”, “200k”)*.
- **`dd_threshold`** *(float $)* — daily drawdown threshold.
- **`distance_to_drawdown`** *(float $)* — current balance − DD threshold.
- **`distance_to_target`** *(float $)* — to profit target.
- **`num_accounts`** *(int)* — unique accounts per user.

---

## 13) Technical Indicators

- **`immediate_reversal_flag`** *(0/1)* — 1 if direction flips vs. previous trade.
- **`last_short_pl`**, **`last_long_pl`** *(float)* — most recent P&L by side.

---

## 14) Streak Features

- **`pos_streak_prev`**, **`neg_streak_prev`** *(int)* — consecutive positive/negative days.
- **`long_streak_prev`**, **`short_streak_prev`** *(int)* — consecutive longs/shorts.
- **`avg_gt_[1|5|10|15]_streak_prev`** *(int)* — days with avg P&L > X pts.
- **`avg_lt_-[1|5|10|15]_streak_prev`** *(int)* — days with avg P&L < −X pts.
- **`trade_gt_[1|5|10|15]_streak_prev`**, **`trade_lt_-[1|5|10|15]_streak_prev`** *(int)* — trades with P&L thresholds.

---

## 15) Rolling Window Features

- **`avg_dur_last_[3|5|10]`** *(sec)* — avg duration of last W completed trades.
- **`avg_gap_last_[3|5|10]`** *(sec)* — avg gap between trades.
- **`avg_pl_pc_last_[3|5|10]`**, **`roll_pnl_avg_[3|5|10]`**, **`roll_pnl_std_[3|5|10]`**.
- **`avg_short_pl_last_[3|5]`**, **`avg_long_pl_last_[3|5]`**.
- **`max_pnl_last_[5|10]`**, **`min_pnl_last_[5|10]`**.
- **`dd_thr_max_last_[1|3|5]d`** — max DD threshold over last W trading days.
- **`dd_thr_max_last_[1|3|5]acc`** — max DD threshold over last W accounts.

---

## 16) Session Analysis

- **`session_bucket`** *(categorical)* — `pre`, `open30`, `mid`, `last90`, `post`.
- **`trades_so_far_today`** *(int)* — user’s trade count today.

---

## 17) Strategy Flags

- **`copy_add_flag`** *(0/1)* — first add ≤ 5 min after entry moved ≥ 2 pts **against** entry (averaging down).
- **`fade_add_flag`** *(0/1)* — first add ≤ 5 min after entry moved ≥ 2 pts **in favor** (pyramiding).

---

## 18) Examples

### Analyze a Single Position

```python
pid = 12345
position_trades = df[df['PositionID_ignore'] == pid].sort_values('DateTime_ignore')
# Expect: one Open, optional Increases/Decreases, one Close

```

### Track a User Across Accounts

```python
user = "7500998@traders_launch.com"
accounts = df[df['User_ignore'] == user]['Account_ignore'].unique()
for acc in accounts:
    adf = df[df['Account_ignore'] == acc]
    n_pos = adf['PositionID_ignore'].nunique()
    final_balance = adf.iloc[-1]['Balance']
    print(f"Account {acc}: {n_pos} positions, Final balance ${final_balance}")

```

### Safe Post-Close Position Read

```python
closed_ids = df[df['Operation'] == 'Close']['PositionID_ignore'].unique()
for pid in closed_ids:
    row = df[df['PositionID_ignore'] == pid].iloc[-1]
    pts = row['Position Points_ignore']
    dur = row['trade_duration_ignore']
    print(f"Position {pid}: {pts} points in {dur/60:.1f} minutes")

```

---

## 19) Modeling & Evaluation Notes

- **Live features only**: columns without `_ignore`/`_target`.
- **Discovery**: safe `_ignore` anytime; position-outcomes only on closed positions.
- **Split** by `PositionID_ignore` (chronological): **60/20/20** (IS/OOS/Hold-out).
- **Goal**: ≥ **4 points/trade after 1-point slippage**.
- **Copy vs Fade**: final payoff sign unchanged vs multiplied by −1.

---

## 20) Additional Notes

1. **Duplicate streak columns** (e.g., `pos_streak_prev.1`) are merge artifacts → ignore.
2. **Time features** are computed **causally** (no forward-looking leakage).
3. **Missing values** appear when insufficient history exists (NaN).
4. **Currency:** USD. **Point value:** 1 MNQ point = **$2.00**.
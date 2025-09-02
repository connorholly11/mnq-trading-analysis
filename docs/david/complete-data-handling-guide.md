> Every column, every quirk, and exact preprocessing code to fully reconstruct the dataset and pipelines.
> 

---

## Primary Data File Specification

- **File path:** `/data/mnq_trades_with_user_step5.csv`
- **Format:** CSV (UTF-8), **~64,000 rows × 89 columns**
- **Delimiter:** Comma, **headers on first row**.

---

## COMPLETE COLUMN REFERENCE (All 89 Columns)

```python
# Complete column mapping with indices (0-based)
COLUMN_MAPPING = {
    0: 'DateTime_ignore',           # Timestamp of trade (YYYY-MM-DD HH:MM:SS)
    1: 'Account_ignore',            # Account ID (integer)
    2: 'User_ignore',               # User email/identifier
    3: 'Qta',                       # Quantity traded (can be negative for sells)
    4: 'Price_ignore',              # Entry price of trade
    5: 'PL',                        # P&L for this specific trade
    6: 'NetPl',                     # Net P&L after costs
    7: 'PositionID_ignore',         # Position identifier (NOT unique per trade!)
    8: 'PositionQuantity',          # Current position size after this trade
    9: 'Operation',                 # Open/Increase/Decrease/Close
    10: 'Balance',                  # Account balance after this trade
    11: 'exit_time_ignore',         # When position was closed
    12: 'Side',                     # 'long' or 'short'
    13: 'entry_to_exit_price_target',  # P&L if we entered here (TARGET)
    14: 'price_diff',               # Price difference calculation
    15: 'operation_count',          # Number of operations in position
    16: 'Entry to exit points_ignore',  # Points from entry to exit
    17: 'account_size',             # Starting account size (often '100k')
    18: 'dd_threshold',             # Drawdown threshold for account
    19: 'distance_to_drawdown',     # Points until drawdown limit
    20: 'distance_to_target',       # Points to profit target
    21: 'Position NetPl_ignore',    # Total position P&L
    22: 'trade_duration_ignore',    # Duration of trade in seconds
    23: 'avg_dur_last_3',          # Average duration of last 3 trades
    24: 'avg_dur_last_5',          # Average duration of last 5 trades
    25: 'avg_dur_last_10',         # Average duration of last 10 trades
    26: 'log_time_since_entry',    # Log of time since position entry
    27: 'hour_of_day',             # Hour (0-23)
    28: 'weekday',                 # Day of week (0=Monday)
    29: 'time_since_last_trade',   # Seconds since last trade
    30: 'avg_gap_last_3',          # Average gap between last 3 trades
    31: 'avg_gap_last_5',          # Average gap between last 5 trades
    32: 'avg_gap_last_10',         # Average gap between last 10 trades
    33: 'pl_pc_last',              # Last P&L percentage
    34: 'avg_pl_pc_last_3',        # Average P&L % last 3
    35: 'avg_pl_pc_last_5',        # Average P&L % last 5
    36: 'avg_pl_pc_last_10',       # Average P&L % last 10
    37: 'roll_pnl_avg_3',          # Rolling 3-trade P&L average
    38: 'roll_pnl_avg_5',          # Rolling 5-trade P&L average
    39: 'roll_pnl_avg_10',         # Rolling 10-trade P&L average
    40: 'roll_pnl_std_3',          # Rolling 3-trade P&L std dev
    41: 'roll_pnl_std_5',          # Rolling 5-trade P&L std dev
    42: 'roll_pnl_std_10',         # Rolling 10-trade P&L std dev
    43: 'num_accounts',            # Number of accounts (metadata)
    44: 'immediate_reversal_flag', # 1 if immediate reversal
    45: 'last_short_pl',          # P&L of last short trade
    46: 'last_long_pl',           # P&L of last long trade
    47: 'avg_short_pl_last_3',    # Average short P&L last 3
    48: 'avg_short_pl_last_5',    # Average short P&L last 5
    49: 'avg_long_pl_last_3',     # Average long P&L last 3
    50: 'avg_long_pl_last_5',     # Average long P&L last 5
    51: 'max_pnl_last_5',          # Maximum P&L in last 5
    52: 'max_pnl_last_10',         # Maximum P&L in last 10
    53: 'min_pnl_last_5',          # Minimum P&L in last 5
    54: 'min_pnl_last_10',         # Minimum P&L in last 10
    55: 'date_ignore',             # Date only (YYYY-MM-DD)
    56: 'dd_thr_max_last_1acc',   # Max DD threshold last 1 account
    57: 'dd_thr_max_last_3acc',   # Max DD threshold last 3 accounts
    58: 'dd_thr_max_last_5acc',   # Max DD threshold last 5 accounts
    59: 'pos_streak_prev',         # Previous positive streak
    60: 'neg_streak_prev',         # Previous negative streak
    61: 'pos_streak_prev.1',       # Duplicate? Check data
    62: 'neg_streak_prev.1',       # Duplicate? Check data
    63: 'avg_gt_1_streak_prev',    # Average streak > 1
    64: 'avg_lt_-1_streak_prev',   # Average streak < -1
    65: 'avg_gt_5_streak_prev',    # Average streak > 5
    66: 'avg_lt_-5_streak_prev',   # Average streak < -5
    67: 'avg_gt_10_streak_prev',   # Average streak > 10
    68: 'avg_lt_-10_streak_prev',  # Average streak < -10
    69: 'avg_gt_15_streak_prev',   # Average streak > 15
    70: 'avg_lt_-15_streak_prev',  # Average streak < -15
    71: 'dd_thr_max_last_1d',      # Max DD threshold last 1 day
    72: 'dd_thr_max_last_3d',      # Max DD threshold last 3 days
    73: 'dd_thr_max_last_5d',      # Max DD threshold last 5 days
    74: 'trade_gt_1_streak_prev',  # Trade streak > 1
    75: 'trade_lt_-1_streak_prev', # Trade streak < -1
    76: 'trade_gt_5_streak_prev',  # Trade streak > 5
    77: 'trade_lt_-5_streak_prev', # Trade streak < -5
    78: 'trade_gt_10_streak_prev', # Trade streak > 10
    79: 'trade_lt_-10_streak_prev',# Trade streak < -10
    80: 'trade_gt_15_streak_prev', # Trade streak > 15
    81: 'trade_lt_-15_streak_prev',# Trade streak < -15
    82: 'copy_add_flag',           # Copy signal flag
    83: 'fade_add_flag',           # Fade signal flag
    84: 'min_from_open',           # Minutes from market open
    85: 'session_bucket',          # Trading session category
    86: 'trades_so_far_today',     # Number of trades today (CRITICAL)
    87: 'long_streak_prev',        # Previous long streak
    88: 'short_streak_prev',       # Previous short streak
    89: 'pct_to_dd_line',          # Percentage to DD line
    90: 'Position shares traded_ignore',  # Shares traded in position
    91: 'Position Points_ignore'   # Total position points
}

```

> Note: PositionID_ignore is not unique per trade; positions can have multiple legs (scale in/out).
> 

---

## CRITICAL COLUMN CATEGORIES

### Never Use in Features (metadata / leakage)

```python
IGNORE_COLUMNS = [
    'DateTime_ignore',
    'Account_ignore',
    'User_ignore',
    'Price_ignore',
    'PositionID_ignore',
    'exit_time_ignore',
    'Entry to exit points_ignore',
    'Position NetPl_ignore',
    'trade_duration_ignore',
    'date_ignore',
    'Position shares traded_ignore',
    'Position Points_ignore'
]

TARGET_COLUMNS = [
    'entry_to_exit_price_target'  # ML target; NEVER a feature
]

```

### Safe Feature Columns

```python
SAFE_FEATURE_COLUMNS = [
    'Qta', 'PL', 'NetPl', 'PositionQuantity', 'Operation', 'Balance',
    'Side', 'price_diff', 'operation_count', 'account_size', 'dd_threshold',
    'distance_to_drawdown', 'distance_to_target',
    'avg_dur_last_3', 'avg_dur_last_5', 'avg_dur_last_10',
    'hour_of_day', 'weekday',
    'trades_so_far_today',
    # plus all rolling / streak features listed above
]

```

---

## DATA QUALITY ISSUES & FIXES

### 1) String values in numeric columns

```python
def fix_account_size(df):
    """
    account_size column contains '100k' instead of 100000
    """
    df['account_size'] = df['account_size'].replace({
        '100k': 100000,
        '50k': 50000,
        '150k': 150000,
        '200k': 200000
    })
    return df

```

### 2) Empty strings instead of NaN

```python
def fix_empty_strings(df):
    """
    Many columns have '' instead of NaN
    """
    df = df.replace('', np.nan)
    df = df.replace(r'^\s*$', np.nan, regex=True)
    return df

```

### 3) Mixed data types → enforce numerics

```python
def convert_numeric_columns(df):
    """
    Ensure numeric columns are actually numeric
    """
    numeric_columns = [
        'Balance', 'Position', 'PositionQuantity',
        'PL', 'NetPl', 'entry_to_exit_price_target',
        'distance_to_drawdown', 'distance_to_target',
        'avg_dur_last_3', 'avg_dur_last_5', 'avg_dur_last_10',
        'trades_so_far_today', 'hour_of_day', 'weekday',
        'roll_pnl_avg_3', 'roll_pnl_avg_5', 'roll_pnl_avg_10',
        'roll_pnl_std_3', 'roll_pnl_std_5', 'roll_pnl_std_10',
        'min_pnl_last_5', 'min_pnl_last_10',
        'max_pnl_last_5', 'max_pnl_last_10'
    ]
    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    return df

```

### 4) `PositionID_ignore` is not unique

```python
def handle_position_id_issue(df):
    """
    One position can have multiple trades (scaling in/out)
    """
    df['unique_trade_id'] = df.index
    df['trade_key'] = (
        df['Account_ignore'].astype(str) + '_' +
        df['PositionID_ignore'].astype(str) + '_' +
        df.groupby(['Account_ignore', 'PositionID_ignore']).cumcount().astype(str)
    )
    return df

```

---

## COMPLETE DATA LOADING PIPELINE

```python
def load_and_prepare_data_complete():
    import pandas as pd
    import numpy as np

    # 1. Load raw data
    df = pd.read_csv('data/mnq_trades_with_user_step5.csv')
    print(f"Loaded {len(df)} rows, {len(df.columns)} columns")

    # 2. Fix string values
    df['account_size'] = df['account_size'].replace({
        '100k': 100000, '50k': 50000, '150k': 150000, '200k': 200000
    })

    # 3. Replace empty strings
    df = df.replace('', np.nan)
    df = df.replace(r'^\s*$', np.nan, regex=True)

    # 4. Convert numeric columns
    numeric_columns = [
        'Balance', 'Position', 'PositionQuantity', 'Qta',
        'PL', 'NetPl', 'entry_to_exit_price_target',
        'distance_to_drawdown', 'distance_to_target',
        'avg_dur_last_3', 'avg_dur_last_5', 'avg_dur_last_10',
        'trades_so_far_today', 'hour_of_day', 'weekday',
        'roll_pnl_avg_3', 'roll_pnl_avg_5', 'roll_pnl_avg_10',
        'roll_pnl_std_3', 'roll_pnl_std_5', 'roll_pnl_std_10',
        'min_pnl_last_5', 'min_pnl_last_10',
        'max_pnl_last_5', 'max_pnl_last_10',
        'price_diff', 'operation_count', 'dd_threshold'
    ]
    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
            print(f"Converted {col}: {df[col].dtype}")

    # 5. Create unique trade identifier
    df['unique_trade_id'] = df.index

    # 6. Parse datetime
    df['DateTime'] = pd.to_datetime(df['DateTime_ignore'], errors='coerce')

    # 7. Sort by account and time
    df = df.sort_values(['Account_ignore', 'DateTime'])

    # 8. Reset index
    df = df.reset_index(drop=True)

    # 9. Derived features
    df['peak_balance'] = df.groupby('Account_ignore')['Balance'].cummax()
    df['drawdown'] = df['peak_balance'] - df['Balance']
    for window in [5, 10, 20]:
        df[f'rolling_{window}_max'] = df.groupby('Account_ignore')['Balance'].rolling(
            window=window, min_periods=1
        ).max().reset_index(level=0, drop=True)
        df[f'rolling_{window}_dd'] = df[f'rolling_{window}_max'] - df['Balance']

    # 10. Data quality checks
    print("\nData Quality Report:")
    print(f"Rows with NaN Balance: {df['Balance'].isna().sum()}")
    print(f"Rows with NaN target: {df['entry_to_exit_price_target'].isna().sum()}")
    print(f"Unique accounts: {df['Account_ignore'].nunique()}")
    print(f"Date range: {df['DateTime'].min()} to {df['DateTime'].max()}")
    print(f"Operations: {df['Operation'].value_counts().to_dict()}")

    return df

```

---

## FILTERING FOR DIFFERENT USE CASES

### Backtesting strategies

```python
def prepare_for_backtesting(df):
    # Cannot trade on Close operations
    df_tradeable = df[df['Operation'] != 'Close'].copy()

    # Remove rows with missing critical data
    df_tradeable = df_tradeable[
        df_tradeable['entry_to_exit_price_target'].notna() &
        df_tradeable['Balance'].notna() &
        df_tradeable['trades_so_far_today'].notna()
    ]
    print(f"Tradeable rows: {len(df_tradeable)} of {len(df)}")
    return df_tradeable

```

### ML training set

```python
def prepare_for_ml(df):
    # Filter operations
    df = df[df['Operation'] != 'Close'].copy()

    # Binary target
    df['is_big_loss'] = (df['entry_to_exit_price_target'] < -5.0).astype(int)

    # Select features (exclude *_ignore and *_target)
    feature_cols = [col for col in df.columns
                   if not col.endswith(('_ignore', '_target'))
                   and col not in ['is_big_loss', 'DateTime']]

    # Keep numeric + encode categoricals
    numeric_features = []
    for col in feature_cols:
        if df[col].dtype in ['float64', 'int64']:
            numeric_features.append(col)
        elif col in ['Operation', 'Side']:
            df[f'{col}_encoded'] = pd.Categorical(df[col]).codes
            numeric_features.append(f'{col}_encoded')

    return df[numeric_features + ['is_big_loss']]

```

---

## DATA SPLITTING PROTOCOL (Chronological ONLY)

```python
def split_data_chronologically(df):
    """
    NEVER use random splits - temporal order critical
    """
    total_len = len(df)
    is_end = int(total_len * 0.6)   # 60% in-sample
    val_end = int(total_len * 0.8)  # 20% validation

    in_sample = df.iloc[:is_end].copy()
    validation = df.iloc[is_end:val_end].copy()
    out_of_sample = df.iloc[val_end:].copy()

    assert len(set(in_sample.index) & set(validation.index)) == 0
    assert len(set(validation.index) & set(out_of_sample.index)) == 0
    assert len(set(in_sample.index) & set(out_of_sample.index)) == 0

    print(f"In-Sample: {len(in_sample)} rows ({is_end/total_len:.1%})")
    print(f"Validation: {len(validation)} rows ({(val_end-is_end)/total_len:.1%})")
    print(f"Out-of-Sample: {len(out_of_sample)} rows ({(total_len-val_end)/total_len:.1%})")

    print(f"\nIS dates: {in_sample['DateTime_ignore'].iloc[0]} to {in_sample['DateTime_ignore'].iloc[-1]}")
    print(f"VAL dates: {validation['DateTime_ignore'].iloc[0]} to {validation['DateTime_ignore'].iloc[-1]}")
    print(f"OOS dates: {out_of_sample['DateTime_ignore'].iloc[0]} to {out_of_sample['DateTime_ignore'].iloc[-1]}")
    return in_sample, validation, out_of_sample

```

---

## CRITICAL DATA UNDERSTANDING

> Each row is not a completed trade — it is a moment you could enter. The column entry_to_exit_price_target shows what would happen if you entered at that row. Fading logic: if the trader loses 10 points, we gain 10 (minus slippage).
> 

```python
"""
Example:
Row 42: Operation='Open', entry_to_exit_price_target=-10.5
Means: If we entered a trade at row 42, we would lose 10.5 points
Our strategy: FADE (bet against) trades we predict will lose
"""

```

### Fade Logic Snippet

```python
def apply_fade_logic(df, signal_mask):
    # Get signaled trades
    trades = df[signal_mask]

    # FADE means reverse the P&L
    our_pnl = -1 * trades['entry_to_exit_price_target']

    # Apply slippage (always costs us)
    our_pnl_after_costs = our_pnl - 1.0  # 1 point slippage
    return our_pnl_after_costs

```

---

## DATA STATISTICS SUMMARY

```python
def calculate_data_statistics(df):
    stats = {
        'total_rows': len(df),
        'unique_accounts': df['Account_ignore'].nunique(),
        'unique_positions': df['PositionID_ignore'].nunique(),
        'date_range': f"{df['DateTime_ignore'].min()} to {df['DateTime_ignore'].max()}",
        'operations': df['Operation'].value_counts().to_dict(),
        'sides': df['Side'].value_counts().to_dict(),
        'avg_balance': df['Balance'].mean(),
        'avg_position_size': df['PositionQuantity'].abs().mean(),
        'avg_trades_per_day': df.groupby(['Account_ignore', 'date_ignore']).size().mean(),
        'profitable_trades_pct': (df['entry_to_exit_price_target'] > 0).mean() * 100,
        'avg_profit': df[df['entry_to_exit_price_target'] > 0]['entry_to_exit_price_target'].mean(),
        'avg_loss': df[df['entry_to_exit_price_target'] < 0]['entry_to_exit_price_target'].mean(),
        'missing_balance': df['Balance'].isna().sum(),
        'missing_target': df['entry_to_exit_price_target'].isna().sum(),
        'close_operations': (df['Operation'] == 'Close').sum()
    }
    return stats

```

---

## COMPLETE EXAMPLE: END-TO-END PIPELINE

```python
def complete_data_pipeline_example():
    """
    Full example from raw CSV to strategy signals
    This is exactly what you need to reconstruct everything
    """
    # 1. Load data
    df = pd.read_csv('data/mnq_trades_with_user_step5.csv')

    # 2. Clean data
    df['account_size'] = df['account_size'].replace('100k', 100000)
    df = df.replace('', np.nan)

    # 3. Convert types
    numeric_cols = ['Balance', 'trades_so_far_today', 'entry_to_exit_price_target']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # 4. Calculate drawdown
    df['peak_balance'] = df.groupby('Account_ignore')['Balance'].cummax()
    df['drawdown'] = df['peak_balance'] - df['Balance']

    # 5. Filter tradeable
    df_trade = df[df['Operation'] != 'Close'].copy()

    # 6. Generate champion signal
    df_trade['signal'] = (
        (df_trade['drawdown'] >= 1000) &
        (df_trade['trades_so_far_today'] >= 15)
    )

    # 7. Calculate performance
    trades = df_trade[df_trade['signal']]
    fade_pnl = -1 * trades['entry_to_exit_price_target'] - 1.0

    print(f"Strategy found {len(trades)} trades")
    print(f"Average P&L after slippage: {fade_pnl.mean():.2f}")
    print(f"Total profit: {fade_pnl.sum():.2f}")
    return df_trade, trades

# Run it
df_processed, profitable_trades = complete_data_pipeline_example()

```
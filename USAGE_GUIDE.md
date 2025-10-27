# Visualization Module - Usage Guide

## Table of Contents

1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Core Functions](#core-functions)
4. [Data Formats](#data-formats)
5. [Customization](#customization)
6. [Common Use Cases](#common-use-cases)
7. [Best Practices](#best-practices)

## Installation

### Option 1: Direct Installation
```bash
pip install -r requirements.txt
```

### Option 2: Package Installation
```bash
pip install -e .
```

### Option 3: Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Quick Start

```python
import numpy as np
import pandas as pd
from visualization import plot_equity_curve

# Create sample data
dates = pd.date_range('2023-01-01', periods=100, freq='D')
equity = 10000 + np.cumsum(np.random.randn(100) * 100)

# Generate plot
fig = plot_equity_curve(equity, dates, title="My Strategy")

# Save to disk
fig.savefig('equity_curve.png', dpi=150, bbox_inches='tight')
```

## Core Functions

### 1. plot_equity_curve()

Display portfolio value over time.

```python
from visualization import plot_equity_curve

fig = plot_equity_curve(
    equity_data=equity_series,
    dates=date_index,
    benchmark=spy_benchmark,  # Optional
    title="Strategy Performance",
    theme="default",
    figsize=(12, 6),
    save_path="equity.png",
    dpi=150
)
```

**Key Parameters:**
- `equity_data`: Portfolio values (Series, DataFrame, or array)
- `dates`: Date index (optional if using pandas with dates)
- `benchmark`: Comparison benchmark (optional)
- `theme`: Color scheme ('default', 'dark', 'light', 'colorblind')
- `save_path`: Automatically save chart when provided

### 2. plot_drawdown()

Visualize portfolio drawdown from peak.

```python
from visualization import plot_drawdown

fig = plot_drawdown(
    equity_data=equity_series,
    dates=date_index,
    title="Drawdown Analysis",
    theme="default"
)
```

**Features:**
- Automatic max drawdown calculation and annotation
- Percentage-based visualization
- Clear indication of underwater periods

### 3. plot_monthly_returns_heatmap()

Create calendar-style monthly returns heatmap.

```python
from visualization import plot_monthly_returns_heatmap

fig = plot_monthly_returns_heatmap(
    returns_data=daily_returns,
    dates=date_index,
    title="Monthly Performance"
)
```

**Notes:**
- Automatically aggregates daily returns to monthly
- Color-coded: green for gains, red for losses
- Shows year-over-year comparison

### 4. plot_strategy_comparison()

Compare multiple strategies side-by-side.

```python
from visualization import plot_strategy_comparison

strategies = {
    'Momentum': momentum_equity,
    'Mean Reversion': mean_rev_equity,
    'Buy & Hold': benchmark
}

fig = plot_strategy_comparison(
    strategies_data=strategies,
    dates=date_index,
    title="Strategy Comparison"
)
```

**Features:**
- Normalized to base 100 for fair comparison
- Multiple color palette support
- Automatic legend generation

### 5. plot_price_with_trades()

Display price action with trade signals and indicators.

```python
from visualization import plot_price_with_trades

fig = plot_price_with_trades(
    price_data=price_series,
    dates=date_index,
    buy_signals=buy_indices,      # [10, 25, 50] or boolean array
    sell_signals=sell_indices,    # [15, 30, 55] or boolean array
    indicators={
        'SMA 20': sma_20,
        'SMA 50': sma_50,
        'Upper Band': upper_band
    },
    title="Price Chart with Signals"
)
```

**Signal Formats:**
- Boolean array: `[False, False, True, False, ...]`
- Index array: `[5, 15, 30, 45]`
- Pandas Series with boolean values

### 6. create_dashboard()

Generate comprehensive multi-chart dashboard.

```python
from visualization import create_dashboard

fig = create_dashboard(
    equity_data=equity,
    returns_data=returns,
    dates=dates,
    price_data=prices,
    buy_signals=buys,
    sell_signals=sells,
    theme="default",
    save_path="dashboard.png"
)
```

**Includes:**
- Equity curve
- Drawdown chart
- Price with trades (if price_data provided)
- Automatic layout optimization

## Data Formats

### Supported Input Types

#### 1. Pandas Series (Recommended)
```python
# Dates automatically extracted from index
equity = pd.Series([10000, 10100, 10200], 
                   index=pd.date_range('2023-01-01', periods=3))
plot_equity_curve(equity)
```

#### 2. Pandas DataFrame
```python
# Uses first column
df = pd.DataFrame({'equity': [10000, 10100, 10200]},
                  index=pd.date_range('2023-01-01', periods=3))
plot_equity_curve(df)
```

#### 3. NumPy Array
```python
# Explicit dates required
equity = np.array([10000, 10100, 10200])
dates = pd.date_range('2023-01-01', periods=3)
plot_equity_curve(equity, dates=dates)
```

#### 4. Python List
```python
# Converted to array internally
equity = [10000, 10100, 10200]
dates = pd.date_range('2023-01-01', periods=3)
plot_equity_curve(equity, dates=dates)
```

### Empty or Missing Data

The module handles edge cases gracefully:

```python
# Empty data
equity = np.array([])
fig = plot_equity_curve(equity)  # Shows "No data available" message

# Mismatched lengths (warnings issued)
equity = np.array([10000, 10100, 10200])
benchmark = np.array([10000, 10050])  # Different length
fig = plot_equity_curve(equity, benchmark=benchmark)
```

## Customization

### Themes

```python
# Available themes
themes = ['default', 'dark', 'light', 'colorblind']

# Apply theme
fig = plot_equity_curve(equity, dates, theme='dark')
```

**Theme Characteristics:**
- **default**: Professional blue/red on light background
- **dark**: Bright colors on dark background (presentations)
- **light**: Subtle colors on white background (reports)
- **colorblind**: Accessible color palette

### Custom Figure Size

```python
# Standard size
fig = plot_equity_curve(equity, dates, figsize=(12, 6))

# Wide format for presentations
fig = plot_equity_curve(equity, dates, figsize=(16, 8))

# Square format
fig = plot_equity_curve(equity, dates, figsize=(10, 10))
```

### Resolution (DPI)

```python
# Standard resolution
fig = plot_equity_curve(equity, dates, dpi=100)

# High resolution for print
fig = plot_equity_curve(equity, dates, dpi=300)

# Web optimization
fig = plot_equity_curve(equity, dates, dpi=72)
```

### Saving Charts

```python
# Direct save via function
fig = plot_equity_curve(equity, dates, save_path='chart.png', dpi=150)

# Save after creation
fig = plot_equity_curve(equity, dates)
fig.savefig('chart.png', dpi=150, bbox_inches='tight')

# Different formats
fig.savefig('chart.pdf')  # PDF
fig.savefig('chart.svg')  # SVG (vector)
fig.savefig('chart.jpg')  # JPEG
```

## Common Use Cases

### 1. Backtesting Results Visualization

```python
from visualization import plot_equity_curve, plot_drawdown

# Load backtest results
backtest_results = load_backtest()  # Your function
equity = backtest_results['portfolio_value']
dates = backtest_results['dates']

# Create visualizations
equity_fig = plot_equity_curve(
    equity, dates,
    title="Backtest Results: Momentum Strategy",
    save_path="backtest_equity.png"
)

drawdown_fig = plot_drawdown(
    equity, dates,
    title="Backtest Drawdown",
    save_path="backtest_drawdown.png"
)
```

### 2. Strategy Comparison Report

```python
from visualization import plot_strategy_comparison

strategies = {
    'Strategy A': strategy_a_equity,
    'Strategy B': strategy_b_equity,
    'Strategy C': strategy_c_equity,
    'Benchmark': spy_equity
}

fig = plot_strategy_comparison(
    strategies,
    dates,
    title="Q4 2023 Strategy Performance",
    theme="light",
    save_path="strategy_comparison.png",
    dpi=300
)
```

### 3. Trade Analysis

```python
from visualization import plot_price_with_trades

# Analyze specific trades
fig = plot_price_with_trades(
    price_data=spy_prices,
    dates=dates,
    buy_signals=entry_points,
    sell_signals=exit_points,
    indicators={
        'SMA 20': sma_20,
        'SMA 50': sma_50,
        'Support': support_level,
        'Resistance': resistance_level
    },
    title="SPY Trades - January 2024"
)
```

### 4. Portfolio Dashboard

```python
from visualization import create_dashboard

# Comprehensive portfolio view
dashboard = create_dashboard(
    equity_data=portfolio_value,
    returns_data=daily_returns,
    dates=dates,
    price_data=portfolio_price,
    buy_signals=rebalance_dates,
    sell_signals=exit_dates,
    theme="default",
    save_path="portfolio_dashboard.png",
    dpi=150
)
```

### 5. Monthly Performance Analysis

```python
from visualization import plot_monthly_returns_heatmap

# Year-over-year monthly comparison
fig = plot_monthly_returns_heatmap(
    returns_data=daily_returns,
    dates=dates,
    title="Monthly Returns: 2022-2024",
    figsize=(14, 8)
)
```

## Best Practices

### 1. Data Preparation

```python
# Ensure datetime index
if not isinstance(df.index, pd.DatetimeIndex):
    df.index = pd.to_datetime(df.index)

# Handle missing values
df = df.fillna(method='ffill')  # or appropriate method

# Remove duplicates
df = df[~df.index.duplicated(keep='first')]
```

### 2. Memory Management

```python
import matplotlib.pyplot as plt

# Close figures when done
fig = plot_equity_curve(equity, dates)
# ... use figure ...
plt.close(fig)  # Free memory

# Or use context manager
with plt.style.context('seaborn-v0_8-darkgrid'):
    fig = plot_equity_curve(equity, dates)
    fig.savefig('chart.png')
    plt.close(fig)
```

### 3. Jupyter Notebook Usage

```python
import matplotlib.pyplot as plt
from visualization import plot_equity_curve

# Enable inline plotting
%matplotlib inline

# Create and display
fig = plot_equity_curve(equity, dates)
plt.show()

# High-resolution display
%config InlineBackend.figure_format = 'retina'
fig = plot_equity_curve(equity, dates, dpi=150)
plt.show()
```

### 4. Batch Processing

```python
import os
from visualization import plot_equity_curve

# Process multiple strategies
output_dir = 'results'
os.makedirs(output_dir, exist_ok=True)

for strategy_name, equity_data in strategies.items():
    filename = f"{output_dir}/{strategy_name.replace(' ', '_')}.png"
    fig = plot_equity_curve(
        equity_data,
        dates,
        title=strategy_name,
        save_path=filename,
        dpi=150
    )
    plt.close(fig)  # Free memory
```

### 5. Error Handling

```python
import warnings
from visualization import plot_equity_curve

# Suppress specific warnings if needed
with warnings.catch_warnings():
    warnings.filterwarnings('ignore', category=UserWarning)
    fig = plot_equity_curve(equity, dates)

# Or handle errors explicitly
try:
    fig = plot_equity_curve(equity, dates)
    fig.savefig('chart.png')
except Exception as e:
    print(f"Error creating chart: {e}")
    # Handle error appropriately
```

## Tips and Tricks

### Performance Optimization

```python
# For large datasets, downsample before plotting
if len(equity) > 10000:
    # Plot every nth point
    n = len(equity) // 1000
    equity_downsampled = equity[::n]
    dates_downsampled = dates[::n]
    fig = plot_equity_curve(equity_downsampled, dates_downsampled)
```

### Custom Titles and Labels

```python
# Dynamic titles with metrics
total_return = (equity[-1] / equity[0] - 1) * 100
title = f"Strategy Performance (Return: {total_return:.2f}%)"
fig = plot_equity_curve(equity, dates, title=title)
```

### Combining with Other Libraries

```python
import matplotlib.pyplot as plt
from visualization import plot_equity_curve

# Create figure with custom layout
fig = plot_equity_curve(equity, dates)
ax = fig.gca()

# Add custom annotations
ax.annotate('Market Crash', 
            xy=(crash_date, equity[crash_idx]),
            xytext=(10, -30), 
            textcoords='offset points',
            arrowprops=dict(arrowstyle='->'))

fig.savefig('annotated_chart.png')
```

## Troubleshooting

### Issue: Dates not displaying correctly
```python
# Ensure datetime format
dates = pd.to_datetime(dates)
fig = plot_equity_curve(equity, dates)
```

### Issue: Figure too small
```python
# Increase figure size
fig = plot_equity_curve(equity, dates, figsize=(16, 10))
```

### Issue: Text cut off in saved image
```python
# Use bbox_inches='tight'
fig.savefig('chart.png', bbox_inches='tight', dpi=150)
```

### Issue: Memory usage with many plots
```python
import matplotlib.pyplot as plt

# Close figures explicitly
for strategy in strategies:
    fig = plot_equity_curve(equity, dates)
    fig.savefig(f'{strategy}.png')
    plt.close(fig)  # Important!
```

## Further Reading

- [Matplotlib Documentation](https://matplotlib.org/stable/contents.html)
- [Seaborn Gallery](https://seaborn.pydata.org/examples/index.html)
- [Pandas Time Series](https://pandas.pydata.org/docs/user_guide/timeseries.html)

## Support

For issues or questions, please refer to the README.md or create an issue in the repository.

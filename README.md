# Visualization Module

A comprehensive Python visualization module for trading strategy analysis and backtesting results. Built with matplotlib and seaborn, this module provides professional-quality charts for equity curves, drawdowns, returns analysis, and trade visualization.

## Features

- **Equity Curve Plotting**: Visualize portfolio value over time with optional benchmark comparison
- **Drawdown Analysis**: Track and display portfolio drawdowns with automatic max drawdown annotation
- **Monthly Returns Heatmap**: Calendar-style heatmap showing monthly performance
- **Strategy Comparison**: Compare multiple strategies side-by-side
- **Price Charts with Trade Markers**: Display price action with entry/exit points and technical indicators
- **Comprehensive Dashboard**: All-in-one view combining multiple charts
- **Customizable Themes**: Multiple color schemes including default, dark, light, and colorblind-friendly
- **Flexible Data Input**: Accepts pandas Series/DataFrames, numpy arrays, and lists
- **Graceful Handling**: Robust handling of varying data lengths and missing data
- **Export Capabilities**: Save charts to disk in high resolution

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

```python
import numpy as np
import pandas as pd
from visualization import plot_equity_curve, plot_price_with_trades

# Sample equity data
dates = pd.date_range('2022-01-01', periods=252, freq='D')
equity = np.cumsum(np.random.randn(252) * 100) + 10000

# Create equity curve
fig = plot_equity_curve(
    equity_data=equity,
    dates=dates,
    title="My Strategy Performance",
    save_path="equity_curve.png"
)
```

## Usage Examples

### 1. Equity Curve with Benchmark

```python
from visualization import plot_equity_curve

fig = plot_equity_curve(
    equity_data=strategy_equity,
    dates=date_index,
    benchmark=spy_benchmark,
    title="Strategy vs SPY",
    theme="default",
    save_path="equity_comparison.png",
    dpi=150
)
```

### 2. Drawdown Chart

```python
from visualization import plot_drawdown

fig = plot_drawdown(
    equity_data=equity_curve,
    dates=date_index,
    title="Strategy Drawdown Analysis",
    theme="dark",
    save_path="drawdown.png"
)
```

### 3. Monthly Returns Heatmap

```python
from visualization import plot_monthly_returns_heatmap

fig = plot_monthly_returns_heatmap(
    returns_data=daily_returns,
    dates=date_index,
    title="Monthly Performance",
    save_path="monthly_heatmap.png"
)
```

### 4. Strategy Comparison

```python
from visualization import plot_strategy_comparison

strategies = {
    'Momentum': momentum_equity,
    'Mean Reversion': mean_rev_equity,
    'Buy & Hold': benchmark_equity
}

fig = plot_strategy_comparison(
    strategies_data=strategies,
    dates=date_index,
    title="Strategy Performance Comparison",
    save_path="comparison.png"
)
```

### 5. Price Chart with Trade Signals

```python
from visualization import plot_price_with_trades

fig = plot_price_with_trades(
    price_data=price_series,
    dates=date_index,
    buy_signals=buy_points,  # Boolean array or indices
    sell_signals=sell_points,
    indicators={
        'SMA 20': sma_20,
        'SMA 50': sma_50
    },
    title="Price Action with Trades",
    save_path="trades.png"
)
```

### 6. Comprehensive Dashboard

```python
from visualization import create_dashboard

fig = create_dashboard(
    equity_data=equity_curve,
    returns_data=daily_returns,
    dates=date_index,
    price_data=price_series,
    buy_signals=buy_points,
    sell_signals=sell_points,
    theme="default",
    save_path="dashboard.png"
)
```

## Themes

The module supports multiple themes:

- **default**: Professional blue/red color scheme with light background
- **dark**: Dark background theme suitable for presentations
- **light**: Clean light theme with subtle colors
- **colorblind**: Colorblind-friendly palette

```python
# Use different themes
fig = plot_equity_curve(equity, dates, theme="dark")
fig = plot_drawdown(equity, dates, theme="colorblind")
```

## Data Format

The module accepts multiple data formats for flexibility:

- **pandas Series**: Automatically uses the index as dates
- **pandas DataFrame**: Uses the first column as values
- **numpy arrays**: Requires separate dates parameter
- **Python lists**: Converted internally to numpy arrays

### Example with Different Formats

```python
# With pandas Series (dates from index)
equity_series = pd.Series(data, index=date_index)
plot_equity_curve(equity_series)

# With numpy array (explicit dates)
equity_array = np.array(data)
plot_equity_curve(equity_array, dates=date_index)

# With DataFrame
df = pd.DataFrame({'equity': data}, index=date_index)
plot_equity_curve(df)
```

## Function Reference

### plot_equity_curve

Plot portfolio equity curve over time.

**Parameters:**
- `equity_data`: Portfolio values over time
- `dates`: Optional date index
- `benchmark`: Optional benchmark for comparison
- `title`: Chart title
- `theme`: Color theme
- `figsize`: Figure dimensions
- `save_path`: Path to save figure
- `dpi`: Resolution for saved figure

**Returns:** matplotlib Figure object

### plot_drawdown

Plot drawdown chart showing decline from peak.

**Parameters:**
- `equity_data`: Portfolio values over time
- `dates`: Optional date index
- `title`: Chart title
- `theme`: Color theme
- `figsize`: Figure dimensions
- `save_path`: Path to save figure
- `dpi`: Resolution for saved figure

**Returns:** matplotlib Figure object

### plot_monthly_returns_heatmap

Create calendar heatmap of monthly returns.

**Parameters:**
- `returns_data`: Return series (daily or other frequency)
- `dates`: Optional date index
- `title`: Chart title
- `theme`: Color theme
- `figsize`: Figure dimensions
- `save_path`: Path to save figure
- `dpi`: Resolution for saved figure

**Returns:** matplotlib Figure object

### plot_strategy_comparison

Compare multiple strategies on the same chart.

**Parameters:**
- `strategies_data`: Dictionary mapping strategy names to equity curves
- `dates`: Optional date index
- `title`: Chart title
- `theme`: Color theme
- `figsize`: Figure dimensions
- `save_path`: Path to save figure
- `dpi`: Resolution for saved figure

**Returns:** matplotlib Figure object

### plot_price_with_trades

Plot price chart with trade entry/exit markers and indicators.

**Parameters:**
- `price_data`: Price series
- `dates`: Optional date index
- `buy_signals`: Boolean array or indices of buy points
- `sell_signals`: Boolean array or indices of sell points
- `indicators`: Dictionary of indicator names to values
- `title`: Chart title
- `theme`: Color theme
- `figsize`: Figure dimensions
- `save_path`: Path to save figure
- `dpi`: Resolution for saved figure

**Returns:** matplotlib Figure object

### create_dashboard

Create comprehensive dashboard with multiple subplots.

**Parameters:**
- `equity_data`: Portfolio values
- `returns_data`: Return series (optional)
- `dates`: Optional date index
- `price_data`: Price series (optional)
- `buy_signals`: Buy points (optional)
- `sell_signals`: Sell points (optional)
- `theme`: Color theme
- `save_path`: Path to save figure
- `dpi`: Resolution for saved figure

**Returns:** matplotlib Figure object

## Demo

Run the demo script to see all features in action:

```bash
python examples/demo.py
```

This will generate sample charts demonstrating all visualization types and save them to `examples/output/`.

## Requirements

- matplotlib >= 3.5.0
- seaborn >= 0.12.0
- numpy >= 1.21.0
- pandas >= 1.3.0

## Use Cases

- **Backtesting Results**: Visualize strategy performance from backtests
- **Portfolio Analysis**: Analyze portfolio performance and risk metrics
- **Research**: Compare different trading strategies
- **Reporting**: Generate professional charts for reports and presentations
- **Jupyter Notebooks**: Interactive analysis in notebooks
- **Automated Reports**: Generate charts programmatically for regular reports

## Advanced Features

### Handling Variable Length Data

The module gracefully handles data of varying lengths:

```python
# Different length strategies are automatically handled
strategies = {
    'Strategy A': equity_a,  # 500 days
    'Strategy B': equity_b,  # 300 days
    'Strategy C': equity_c   # 450 days
}
plot_strategy_comparison(strategies, dates)
```

### Customizing Figure Size

```python
# Custom figure size
fig = plot_equity_curve(
    equity,
    dates,
    figsize=(16, 8),  # Width x Height in inches
    dpi=300           # High resolution
)
```

### Using in Jupyter Notebooks

```python
import matplotlib.pyplot as plt
from visualization import plot_equity_curve

# Create plot
fig = plot_equity_curve(equity, dates)

# Display in notebook
plt.show()

# Save to file
fig.savefig('my_chart.png', dpi=150, bbox_inches='tight')
```

## Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

## License

MIT License

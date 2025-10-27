# Performance Analytics Module

A comprehensive performance analytics and reporting module for backtesting trading strategies.

## Features

### 1. Comprehensive Metrics Calculation

The module calculates all essential performance metrics:

- **Return Metrics:**
  - Total Return
  - CAGR (Compound Annual Growth Rate)
  - Annualized Return

- **Risk Metrics:**
  - Sharpe Ratio
  - Sortino Ratio
  - Maximum Drawdown
  - Calmar Ratio
  - Volatility (Annualized)
  - Skewness
  - Kurtosis

- **Trade Statistics:**
  - Total Trades
  - Winning/Losing Trades
  - Win Rate
  - Profit Factor
  - Average Win/Loss ($ and %)
  - Largest Win/Loss

- **Exposure Metrics:**
  - Exposure Time (percentage of time in market)
  - Trading Period (days and years)

### 2. Trade-Level Statistics

Detailed analysis of individual trades:

- Holding periods for each trade
- Average, median, min, max holding periods
- Winning vs losing trade holding periods
- Per-trade P&L and returns

### 3. Return Series Aggregation

Returns are aggregated at multiple timeframes:

- **Daily Returns:** Day-by-day performance
- **Monthly Returns:** Month-by-month aggregation
- **Yearly Returns:** Year-by-year aggregation

Each aggregation includes return percentages and equity values.

### 4. Export Capabilities

Multiple export formats supported:

- **CSV Export:** Metrics, trades, and return series
- **JSON Export:** Structured data with metadata
- **Batch Export:** All reports at once

### 5. Multi-Strategy Support

Compare and consolidate multiple strategies:

- **Consolidation:** Combine metrics from multiple strategies
- **Comparison:** Side-by-side comparison of key metrics
- **Best Strategy:** Identify best performer by any metric
- **Per-Strategy Reports:** Generate detailed reports for each strategy

## Installation

No additional dependencies beyond standard scientific Python stack:

```bash
pip install pandas numpy
```

## Quick Start

### Single Strategy Analysis

```python
from backtest_engine import PerformanceAnalytics

# Assume you have backtest results from your engine
results = {
    'strategy': 'My Strategy',
    'symbol': 'AAPL',
    'initial_capital': 100000.0,
    'final_capital': 125000.0,
    'total_return': 0.25,
    'positions': positions_df,  # DataFrame with equity curve
    'trades': trades_df,        # DataFrame with trade history
    # ... other results
}

# Create analytics instance
analytics = PerformanceAnalytics(results, strategy_name="My Strategy")

# Calculate all metrics
metrics = analytics.calculate_metrics()
trade_stats = analytics.calculate_trade_statistics()
return_series = analytics.calculate_return_series()

# Print summary
analytics.print_summary()

# Export results
analytics.export_to_csv("output/metrics.csv")
analytics.export_to_json("output/metrics.json")
analytics.export_trades("output/trades.csv")
analytics.export_return_series("output/")
```

### Multi-Strategy Analysis

```python
from backtest_engine import PerformanceAnalytics, MultiStrategyAnalytics

# Create multi-strategy analytics
multi_analytics = MultiStrategyAnalytics()

# Add multiple strategies
for strategy_name, results in strategy_results.items():
    analytics = PerformanceAnalytics(results, strategy_name=strategy_name)
    analytics.calculate_metrics()
    multi_analytics.add_strategy(strategy_name, analytics)

# Consolidate and compare
consolidated = multi_analytics.consolidate_metrics()
multi_analytics.print_comparison()

# Find best strategy
best_name, best_value = multi_analytics.get_best_strategy('sharpe_ratio')
print(f"Best Sharpe Ratio: {best_name} ({best_value:.2f})")

# Export consolidated results
multi_analytics.export_consolidated_metrics("output/consolidated.csv")
multi_analytics.export_comparison("output/comparison.csv")
```

## Running the Example

A comprehensive example demonstrating all features:

```bash
python example_analytics.py
```

This will:
1. Generate sample backtest results
2. Calculate all metrics and statistics
3. Demonstrate multi-strategy analysis
4. Export all reports to the `output/` directory

## Output Files

The module generates the following outputs:

### Single Strategy
- `metrics.csv` / `metrics.json` - All performance metrics
- `trades.csv` / `trades.json` - Complete trade log
- `returns_daily.csv` - Daily return series
- `returns_monthly.csv` - Monthly aggregated returns
- `returns_yearly.csv` - Yearly aggregated returns

### Multi-Strategy
- `consolidated_metrics.csv` / `consolidated_metrics.json` - All strategies combined
- `strategy_comparison.csv` - Key metrics comparison

### Per-Strategy Reports
- `{strategy_name}/metrics.csv`
- `{strategy_name}/metrics.json`
- `{strategy_name}/trades.csv`
- `{strategy_name}/trades.json`
- `{strategy_name}/returns_*.csv`

## Metrics Reference

### Performance Metrics

| Metric | Description | Formula/Calculation |
|--------|-------------|---------------------|
| **Total Return** | Overall return percentage | (Final - Initial) / Initial |
| **CAGR** | Compound Annual Growth Rate | (Final/Initial)^(1/years) - 1 |
| **Sharpe Ratio** | Risk-adjusted return | (Return - RiskFree) / StdDev * √252 |
| **Sortino Ratio** | Downside risk-adjusted return | (Return - RiskFree) / DownsideStdDev * √252 |
| **Max Drawdown** | Largest peak-to-trough decline | Min((Equity - RunningMax) / RunningMax) |
| **Calmar Ratio** | Return to max drawdown ratio | AnnualizedReturn / |MaxDrawdown| |
| **Volatility** | Annualized standard deviation | StdDev(returns) * √252 |
| **Win Rate** | Percentage of winning trades | WinningTrades / TotalTrades |
| **Profit Factor** | Gross profit to gross loss ratio | GrossProfit / |GrossLoss| |
| **Exposure Time** | Time in market percentage | DaysWithPosition / TotalDays |

### Trade Statistics

- **Holding Periods:** Time between entry and exit for each trade
- **Average Holding Period:** Mean duration of all trades
- **Median Holding Period:** Middle value of all holding periods
- **Min/Max Holding Period:** Shortest and longest trade durations

## Integration with Backtest Engine

The analytics module expects backtest results in the following format:

```python
results = {
    'strategy': str,              # Strategy name
    'symbol': str,                # Trading symbol
    'initial_capital': float,     # Starting capital
    'final_capital': float,       # Ending capital
    'total_return': float,        # Overall return as decimal
    'total_trades': int,          # Number of trades
    'winning_trades': int,        # Number of winning trades
    'losing_trades': int,         # Number of losing trades
    'positions': pd.DataFrame,    # Equity curve with columns:
                                  #   - holdings: position size
                                  #   - cash: cash balance
                                  #   - total: total equity
                                  #   - returns: daily returns
    'trades': pd.DataFrame,       # Trade log with columns:
                                  #   - date: trade date
                                  #   - type: 'BUY' or 'SELL'
                                  #   - price: execution price
                                  #   - size: position size
                                  #   - pnl: profit/loss (for SELL)
                                  #   - return: return % (for SELL)
}
```

## Advanced Usage

### Custom Risk-Free Rate

```python
metrics = analytics.calculate_metrics(risk_free_rate=0.03)  # 3% annual
```

### Filter Exports

```python
# Export only winning trades
winning_trades = trades_df[trades_df['pnl'] > 0]
# ... export custom DataFrame
```

### Custom Metrics

Extend the `PerformanceAnalytics` class to add custom metrics:

```python
class CustomAnalytics(PerformanceAnalytics):
    def calculate_custom_metric(self):
        # Your custom calculation
        return custom_value
```

## Testing

The module includes comprehensive examples that serve as integration tests. Run:

```bash
python example_analytics.py
```

Expected output:
- Console output showing all calculated metrics
- Output directory with all exported files
- Demonstration of multi-strategy consolidation

## Requirements

- Python 3.7+
- pandas
- numpy

## License

This module is part of the backtest engine framework.

## Support

For issues or questions, please refer to the example script which demonstrates all features.

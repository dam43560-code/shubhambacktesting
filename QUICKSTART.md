# Quick Start Guide

## Installation

```bash
pip install pandas numpy
```

## Basic Usage

```python
from backtest_engine import PerformanceAnalytics

# Your backtest results (from any backtest engine)
results = {
    'strategy': 'My Strategy',
    'symbol': 'AAPL',
    'initial_capital': 100000.0,
    'final_capital': 125000.0,
    'total_return': 0.25,
    'total_trades': 50,
    'winning_trades': 35,
    'losing_trades': 15,
    'positions': positions_df,  # DataFrame with equity curve
    'trades': trades_df         # DataFrame with trade history
}

# Create analytics instance
analytics = PerformanceAnalytics(results)

# Calculate all metrics
metrics = analytics.calculate_metrics()

# Print summary to console
analytics.print_summary()

# Export results
analytics.export_to_csv("metrics.csv")
analytics.export_to_json("metrics.json")
analytics.export_trades("trades.csv")
```

## Multi-Strategy Comparison

```python
from backtest_engine import MultiStrategyAnalytics

# Create multi-strategy analytics
multi = MultiStrategyAnalytics()

# Add each strategy
for name, results in strategies.items():
    analytics = PerformanceAnalytics(results, strategy_name=name)
    analytics.calculate_metrics()
    multi.add_strategy(name, analytics)

# Compare strategies
multi.print_comparison()

# Export consolidated results
multi.export_consolidated_metrics("all_strategies.csv")
```

## Run Example

```bash
python example_analytics.py
```

This generates:
- Console output with all metrics
- CSV and JSON exports
- Daily/monthly/yearly return series
- Multi-strategy comparison
- Per-strategy detailed reports

## Metrics Calculated

- **Returns**: Total Return, CAGR, Annualized Return
- **Risk**: Sharpe, Sortino, Max Drawdown, Calmar, Volatility
- **Trades**: Win Rate, Profit Factor, Avg Win/Loss
- **Exposure**: Time in Market, Holding Periods

Total: 33 comprehensive metrics

## File Outputs

Single strategy:
- `metrics.csv` / `metrics.json`
- `trades.csv` / `trades.json`
- `returns_daily.csv`
- `returns_monthly.csv`
- `returns_yearly.csv`

Multi-strategy:
- `consolidated_metrics.csv` / `.json`
- `strategy_comparison.csv`

Per-strategy:
- `{strategy_name}/` directory with all files

## Validate Installation

```bash
python test_acceptance.py
```

This runs all acceptance tests and confirms everything works.

## More Information

- **README.md** - Full documentation
- **IMPLEMENTATION.md** - Technical details
- **example_analytics.py** - Complete examples

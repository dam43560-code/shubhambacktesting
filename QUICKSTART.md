# Quick Start Guide

Get started with the Backtest Engine in 5 minutes!

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Run Your First Backtest

### Option 1: Command Line (Easiest)

```bash
# Basic run with defaults (AAPL, 2022-2023, MA Crossover)
python main.py

# Try different symbols
python main.py --symbol TSLA
python main.py --symbol MSFT

# Try different strategies
python main.py --strategy MR  # Mean Reversion
python main.py --strategy MA  # Moving Average (default)

# Custom date range
python main.py --symbol GOOGL --start 2020-01-01 --end 2023-12-31
```

### Option 2: Configuration File

1. Copy the example config:
```bash
cp config_example.yaml my_config.yaml
```

2. Edit `my_config.yaml` to customize your backtest

3. Run with config:
```bash
python main.py --config my_config.yaml
```

### Option 3: Python Code

```python
from backtest_engine import *

# Fetch data
fetcher = DataFetcher()
data = fetcher.fetch(["AAPL"], start_date="2022-01-01", end_date="2023-12-31")

# Create strategy
strategy = MovingAverageCrossoverStrategy(short_window=20, long_window=50)

# Run backtest
engine = BacktestEngine(initial_capital=100000)
results = engine.run(data["AAPL"], strategy, symbol="AAPL")

# Analyze results
analytics = PerformanceAnalytics(results)
analytics.print_summary()

# Generate visualizations
visualizer = Visualizer(results)
visualizer.create_full_report()
```

### Option 4: Jupyter Notebook

Open and run `example_notebook.ipynb` for an interactive experience.

## What You Get

After running a backtest, check the `output/` directory for:

- 📊 **5 Charts**: equity curve, drawdown, signals, returns distribution, monthly returns
- 📈 **metrics.csv**: All performance metrics
- 📝 **trades.csv**: Complete trade history
- 📋 **backtest.log**: Detailed execution log

## Understanding the Output

### Key Metrics

- **Total Return**: Overall profit/loss percentage
- **Sharpe Ratio**: Risk-adjusted returns (higher is better, >1 is good)
- **Max Drawdown**: Worst peak-to-trough decline (lower is better)
- **Win Rate**: Percentage of profitable trades

### Performance Interpretation

| Sharpe Ratio | Rating |
|--------------|--------|
| < 0          | Poor   |
| 0 - 1        | Fair   |
| 1 - 2        | Good   |
| > 2          | Excellent |

| Max Drawdown | Rating |
|--------------|--------|
| > -10%       | Excellent |
| -10% to -20% | Good |
| -20% to -30% | Fair |
| < -30%       | Poor |

## Next Steps

1. **Try different strategies**: Experiment with MA, MR (Mean Reversion), or create your own
2. **Optimize parameters**: Adjust moving average windows, risk settings, etc.
3. **Test multiple symbols**: Compare performance across different stocks
4. **Extend the timeframe**: Test on longer historical periods
5. **Create custom strategies**: See README.md section on "Customizing Strategies"

## Common Issues

**Error: "No module named 'yaml'"**
- Solution: `pip install pyyaml`

**Error: "No data retrieved"**
- Check your internet connection
- Verify the symbol is valid
- Try a different date range

**Warning: "Not enough data for monthly returns plot"**
- This is normal for short backtests (< 1 month)
- Use a longer date range for full visualizations

## Need Help?

- Read the full [README.md](README.md) for detailed documentation
- Check the [example_notebook.ipynb](example_notebook.ipynb) for interactive examples
- Review [config_example.yaml](config_example.yaml) for configuration options

Happy backtesting! 🚀

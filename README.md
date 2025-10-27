# Backtest Engine

A powerful yet simple Python framework for backtesting algorithmic trading strategies. This engine provides a complete workflow for testing trading strategies on historical market data, calculating performance metrics, and generating comprehensive visualizations.

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage Examples](#usage-examples)
- [Strategies](#strategies)
- [Risk Management](#risk-management)
- [Configuration](#configuration)
- [Analytics & Metrics](#analytics--metrics)
- [Visualization](#visualization)
- [Exporting Results](#exporting-results)
- [Customizing Strategies](#customizing-strategies)
- [Notebook Integration](#notebook-integration)
- [Sample Results](#sample-results)
- [Contributing](#contributing)

## ✨ Features

- **Easy-to-use API** - Simple, intuitive interface for backtesting strategies
- **Multiple Data Sources** - Fetch data from Yahoo Finance and other sources
- **Built-in Strategies** - Pre-implemented strategies including Moving Average Crossover, Mean Reversion, and RSI
- **Comprehensive Analytics** - Calculate 20+ performance metrics including Sharpe ratio, max drawdown, win rate, and more
- **Rich Visualizations** - Generate professional charts including equity curves, drawdowns, and monthly returns heatmaps
- **Risk Management** - Built-in position sizing, stop-loss, and risk controls
- **Flexible Configuration** - Configure via YAML/JSON files or programmatically
- **CLI Support** - Run backtests from command line with simple arguments
- **Export Capabilities** - Export trades, metrics, and reports to CSV
- **Extensible Design** - Easy to add custom strategies and indicators

## 🏗️ Architecture

The framework is organized into modular components:

```
backtest_engine/
├── __init__.py           # Package initialization
├── data_fetcher.py       # Data retrieval from market sources
├── strategy.py           # Strategy implementations and base class
├── engine.py             # Core backtesting engine
├── analytics.py          # Performance metrics calculation
└── visualizer.py         # Chart and plot generation
```

**Component Flow:**

```
Data Fetcher → Strategy → Engine → Analytics → Visualizer
     ↓            ↓          ↓         ↓           ↓
  Market Data   Signals   Trades   Metrics      Charts
```

1. **Data Fetcher**: Retrieves historical OHLCV data from Yahoo Finance or other sources
2. **Strategy**: Generates buy/sell signals based on technical indicators
3. **Engine**: Executes trades, manages positions, and tracks portfolio value
4. **Analytics**: Calculates comprehensive performance metrics
5. **Visualizer**: Creates professional charts and visualizations

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Install Dependencies

```bash
# Clone the repository (or download the files)
git clone <repository-url>
cd backtest-engine

# Install required packages
pip install -r requirements.txt
```

### Requirements

The framework requires the following packages:

```
pandas>=2.0.0          # Data manipulation
numpy>=1.24.0          # Numerical computing
matplotlib>=3.7.0      # Plotting and visualization
seaborn>=0.12.0        # Statistical visualization
yfinance>=0.2.0        # Yahoo Finance data
pyyaml>=6.0            # YAML configuration support
tabulate>=0.9.0        # Table formatting
colorama>=0.4.6        # Colored terminal output
```

## 🎯 Quick Start

Run your first backtest in 3 simple steps:

### 1. Basic Command Line Usage

```bash
# Run with default settings (AAPL, MA Crossover, 2022-2023)
python main.py

# Specify symbol and strategy
python main.py --symbol TSLA --strategy MA

# Custom date range
python main.py --symbol MSFT --start 2020-01-01 --end 2023-12-31
```

### 2. Using Configuration File

```bash
# Run with YAML configuration
python main.py --config config_example.yaml
```

### 3. Programmatic Usage

```python
from backtest_engine import (
    DataFetcher, 
    MovingAverageCrossoverStrategy,
    BacktestEngine,
    PerformanceAnalytics,
    Visualizer
)

# Fetch data
fetcher = DataFetcher()
data = fetcher.fetch(["AAPL"], start_date="2022-01-01", end_date="2023-12-31")

# Configure strategy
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

## 💡 Usage Examples

### Example 1: Simple Moving Average Crossover

```python
from backtest_engine import DataFetcher, MovingAverageCrossoverStrategy, BacktestEngine

# Fetch data for Apple stock
fetcher = DataFetcher(source="yahoo")
data = fetcher.fetch(["AAPL"], period="2y")

# Create MA crossover strategy (20-day and 50-day)
strategy = MovingAverageCrossoverStrategy(
    short_window=20,
    long_window=50,
    name="MA_20_50"
)

# Initialize engine with $100k capital
engine = BacktestEngine(
    initial_capital=100000,
    commission=0.001,  # 0.1% commission
    slippage=0.0005    # 0.05% slippage
)

# Run backtest
results = engine.run(data["AAPL"], strategy, symbol="AAPL")
print(f"Total Return: {results['total_return']*100:.2f}%")
```

### Example 2: Mean Reversion Strategy

```python
from backtest_engine import MeanReversionStrategy

# Create mean reversion strategy using Bollinger Bands
strategy = MeanReversionStrategy(
    window=20,      # 20-day moving average
    num_std=2.0,    # 2 standard deviations
    name="BB_MeanReversion"
)

# Run backtest
results = engine.run(data["AAPL"], strategy, symbol="AAPL")
```

### Example 3: Multiple Symbols Comparison

```python
symbols = ["AAPL", "MSFT", "GOOGL"]
results_dict = {}

for symbol in symbols:
    data = fetcher.fetch([symbol], period="1y")
    strategy = MovingAverageCrossoverStrategy()
    engine = BacktestEngine()
    results_dict[symbol] = engine.run(data[symbol], strategy, symbol=symbol)

# Compare results
for symbol, results in results_dict.items():
    print(f"{symbol}: {results['total_return']*100:.2f}%")
```

## 📊 Strategies

The framework includes several pre-built strategies that you can use immediately or customize.

### 1. Moving Average Crossover Strategy

**Description**: Generates buy signals when short-term MA crosses above long-term MA, and sell signals on the opposite crossover.

**Parameters**:
- `short_window` (int): Short moving average period (default: 20)
- `long_window` (int): Long moving average period (default: 50)

**Use Case**: Trend-following strategy, best in trending markets

**Example**:
```python
strategy = MovingAverageCrossoverStrategy(
    short_window=10,
    long_window=30,
    name="Fast_MA_Crossover"
)
```

### 2. Mean Reversion Strategy (Bollinger Bands)

**Description**: Buys when price drops below lower Bollinger Band (oversold), sells when price rises above upper band (overbought).

**Parameters**:
- `window` (int): Moving average window (default: 20)
- `num_std` (float): Number of standard deviations for bands (default: 2.0)

**Use Case**: Range-bound markets, works well with volatile stocks

**Example**:
```python
strategy = MeanReversionStrategy(
    window=20,
    num_std=2.5,
    name="Wide_BB_Strategy"
)
```

### 3. RSI Strategy

**Description**: Uses Relative Strength Index to identify overbought/oversold conditions.

**Parameters**:
- `period` (int): RSI calculation period (default: 14)
- `oversold` (int): Oversold threshold (default: 30)
- `overbought` (int): Overbought threshold (default: 70)

**Use Case**: Identifying reversal points, momentum trading

**Example**:
```python
from backtest_engine.strategy import RSIStrategy

strategy = RSIStrategy(
    period=14,
    oversold=25,
    overbought=75
)
```

## 🛡️ Risk Management

The engine includes robust risk management features to protect capital and manage positions effectively.

### Position Sizing

The engine automatically calculates position sizes based on available capital and risk parameters:

```python
engine = BacktestEngine(
    initial_capital=100000,
    risk_per_trade=0.02,    # Risk 2% per trade
    max_positions=3          # Maximum 3 concurrent positions
)
```

### Transaction Costs

Realistic transaction costs are automatically applied:

```python
engine = BacktestEngine(
    commission=0.001,   # 0.1% commission per trade
    slippage=0.0005     # 0.05% slippage
)
```

### Risk Settings Explained

| Parameter | Description | Typical Range | Default |
|-----------|-------------|---------------|---------|
| `initial_capital` | Starting portfolio value | $10k - $1M+ | $100k |
| `commission` | Transaction fee (fraction) | 0.0001 - 0.01 | 0.001 |
| `slippage` | Market impact cost (fraction) | 0.0001 - 0.005 | 0.0005 |
| `risk_per_trade` | Max risk per position (fraction) | 0.01 - 0.05 | 0.02 |
| `max_positions` | Max concurrent positions | 1 - 10 | 1 |

### Example: Conservative vs Aggressive Settings

**Conservative**:
```python
engine = BacktestEngine(
    initial_capital=100000,
    commission=0.001,
    slippage=0.001,
    risk_per_trade=0.01,    # Only 1% per trade
    max_positions=1
)
```

**Aggressive**:
```python
engine = BacktestEngine(
    initial_capital=100000,
    commission=0.0005,
    slippage=0.0003,
    risk_per_trade=0.05,    # 5% per trade
    max_positions=5
)
```

## ⚙️ Configuration

### YAML Configuration

Create a `config.yaml` file for easy configuration management:

```yaml
# Data Configuration
data:
  source: yahoo
  symbols:
    - AAPL
    - MSFT
  start_date: "2022-01-01"
  end_date: "2023-12-31"

# Strategy Configuration
strategy:
  name: "MA_Crossover"
  type: "MovingAverageCrossoverStrategy"
  parameters:
    short_window: 20
    long_window: 50

# Engine Configuration
engine:
  initial_capital: 100000.0
  commission: 0.001
  slippage: 0.0005
  risk_per_trade: 0.02
  max_positions: 1

# Output Configuration
output:
  directory: "output"
  save_plots: true
  export_trades: true
  export_metrics: true
  show_plots: false

# Logging Configuration
logging:
  level: INFO
  file: "backtest.log"
```

**Run with config**:
```bash
python main.py --config config.yaml
```

### JSON Configuration

You can also use JSON format:

```json
{
  "data": {
    "source": "yahoo",
    "symbols": ["AAPL"],
    "period": "1y"
  },
  "strategy": {
    "type": "MovingAverageCrossoverStrategy",
    "parameters": {
      "short_window": 20,
      "long_window": 50
    }
  },
  "engine": {
    "initial_capital": 100000,
    "commission": 0.001
  }
}
```

### Programmatic Configuration

```python
config = {
    "data": {
        "symbols": ["AAPL", "MSFT"],
        "start_date": "2022-01-01",
        "end_date": "2023-12-31"
    },
    "strategy": {
        "type": "MA",
        "parameters": {
            "short_window": 15,
            "long_window": 45
        }
    }
}

# Use configuration
fetcher = DataFetcher()
data = fetcher.fetch(**config["data"])
```

## 📈 Analytics & Metrics

The `PerformanceAnalytics` class calculates comprehensive performance metrics:

### Returns Metrics
- **Total Return**: Overall percentage return
- **Annualized Return**: Compound annual growth rate (CAGR)

### Risk Metrics
- **Sharpe Ratio**: Risk-adjusted return (higher is better)
- **Sortino Ratio**: Downside risk-adjusted return
- **Max Drawdown**: Largest peak-to-trough decline
- **Calmar Ratio**: Return vs. max drawdown
- **Volatility**: Standard deviation of returns (annualized)

### Trade Statistics
- **Total Trades**: Number of round-trip trades
- **Win Rate**: Percentage of profitable trades
- **Profit Factor**: Gross profit / gross loss
- **Average Win/Loss**: Mean profit/loss per trade
- **Largest Win/Loss**: Best and worst single trades

### Distribution Statistics
- **Skewness**: Asymmetry of return distribution
- **Kurtosis**: Tail risk measure

### Usage

```python
analytics = PerformanceAnalytics(results)

# Calculate all metrics
metrics = analytics.calculate_metrics()

# Print formatted summary
analytics.print_summary()

# Access specific metrics
print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.3f}")
print(f"Win Rate: {metrics['win_rate']*100:.2f}%")
print(f"Max Drawdown: {metrics['max_drawdown_pct']:.2f}%")
```

## 📊 Visualization

The `Visualizer` class creates professional charts and plots:

### Available Plots

1. **Equity Curve**: Portfolio value over time
2. **Drawdown Chart**: Underwater equity curve showing drawdowns
3. **Returns Distribution**: Histogram and Q-Q plot of returns
4. **Trading Signals**: Price chart with buy/sell markers
5. **Monthly Returns Heatmap**: Calendar-style monthly performance

### Creating Visualizations

```python
# Create visualizer
visualizer = Visualizer(results, output_dir="output")

# Generate individual plots
visualizer.plot_equity_curve(save=True, show=False)
visualizer.plot_drawdown(save=True, show=False)
visualizer.plot_returns_distribution(save=True, show=False)
visualizer.plot_signals(save=True, show=False)
visualizer.plot_monthly_returns(save=True, show=False)

# Or create all plots at once
visualizer.create_full_report(show=False)
```

All plots are saved as high-resolution PNG files (300 DPI) in the output directory.

### Customizing Plots

```python
import matplotlib.pyplot as plt

# Customize before creating visualizer
plt.rcParams['figure.figsize'] = (16, 10)
plt.rcParams['font.size'] = 12

visualizer = Visualizer(results)
visualizer.create_full_report()
```

## 💾 Exporting Results

### Export Metrics to CSV

```python
analytics = PerformanceAnalytics(results)
analytics.calculate_metrics()
analytics.export_to_csv("output/metrics.csv")
```

**Output**: Single-row CSV with all performance metrics

### Export Trade History

```python
analytics.export_trades("output/trades.csv")
```

**Output**: CSV with columns:
- `date`: Trade execution date
- `type`: BUY or SELL
- `price`: Execution price
- `size`: Number of shares
- `cost/proceeds`: Transaction value
- `pnl`: Profit/loss (for sells)
- `return`: Percentage return (for sells)

### Export Equity Curve

```python
equity_curve = engine.get_equity_curve()
equity_curve.to_csv("output/equity_curve.csv")
```

**Output**: CSV with columns:
- `date`: Index (date)
- `holdings`: Number of shares held
- `cash`: Cash balance
- `total`: Total portfolio value
- `returns`: Daily returns

### Complete Export Example

```python
from pathlib import Path

# Create output directory
output_dir = Path("results/my_backtest")
output_dir.mkdir(parents=True, exist_ok=True)

# Run backtest
results = engine.run(data, strategy, symbol="AAPL")

# Export everything
analytics = PerformanceAnalytics(results)
analytics.calculate_metrics()
analytics.export_to_csv(output_dir / "metrics.csv")
analytics.export_trades(output_dir / "trades.csv")

engine.get_equity_curve().to_csv(output_dir / "equity_curve.csv")

visualizer = Visualizer(results, output_dir=str(output_dir))
visualizer.create_full_report()

print(f"All results exported to {output_dir}")
```

## 🔧 Customizing Strategies

Create your own custom strategies by extending the `Strategy` base class:

### Step 1: Create Custom Strategy

```python
from backtest_engine.strategy import Strategy
import pandas as pd
import numpy as np

class MyCustomStrategy(Strategy):
    """
    Custom strategy implementation
    """
    
    def __init__(self, param1=10, param2=20, name="Custom"):
        config = {
            "param1": param1,
            "param2": param2
        }
        super().__init__(name, config)
        self.param1 = param1
        self.param2 = param2
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals
        
        Args:
            data: DataFrame with OHLCV data
            
        Returns:
            DataFrame with signal column
        """
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0.0
        
        # Your custom logic here
        # Example: Simple price momentum
        signals['momentum'] = data['Close'].pct_change(self.param1)
        signals.loc[signals['momentum'] > 0.02, 'signal'] = 1.0
        signals.loc[signals['momentum'] < -0.02, 'signal'] = -1.0
        
        # Generate trading orders
        signals['positions'] = signals['signal'].diff()
        
        return signals
```

### Step 2: Use Custom Strategy

```python
# Create instance
my_strategy = MyCustomStrategy(param1=15, param2=30, name="Momentum_Strategy")

# Run backtest
results = engine.run(data, my_strategy, symbol="AAPL")
```

### Advanced: Multi-Indicator Strategy

```python
class MultiIndicatorStrategy(Strategy):
    """
    Combines multiple technical indicators
    """
    
    def __init__(self, ma_window=20, rsi_period=14, name="Multi"):
        config = {
            "ma_window": ma_window,
            "rsi_period": rsi_period
        }
        super().__init__(name, config)
        self.ma_window = ma_window
        self.rsi_period = rsi_period
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0.0
        
        # Calculate MA
        signals['ma'] = data['Close'].rolling(self.ma_window).mean()
        
        # Calculate RSI
        delta = data['Close'].diff()
        gain = delta.where(delta > 0, 0).rolling(self.rsi_period).mean()
        loss = -delta.where(delta < 0, 0).rolling(self.rsi_period).mean()
        rs = gain / loss
        signals['rsi'] = 100 - (100 / (1 + rs))
        
        # Combined signal: Buy when price > MA AND RSI < 40
        buy_condition = (data['Close'] > signals['ma']) & (signals['rsi'] < 40)
        signals.loc[buy_condition, 'signal'] = 1.0
        
        # Sell when price < MA OR RSI > 70
        sell_condition = (data['Close'] < signals['ma']) | (signals['rsi'] > 70)
        signals.loc[sell_condition, 'signal'] = -1.0
        
        signals['positions'] = signals['signal'].diff()
        
        return signals
```

## 📓 Notebook Integration

The framework works seamlessly with Jupyter notebooks:

### Installation in Notebook

```python
# Install in notebook cell
!pip install pandas numpy matplotlib seaborn yfinance pyyaml tabulate colorama
```

### Usage in Notebook

```python
# Cell 1: Imports
from backtest_engine import *
import pandas as pd
import matplotlib.pyplot as plt
%matplotlib inline

# Cell 2: Fetch Data
fetcher = DataFetcher()
data = fetcher.fetch(["AAPL"], period="1y")
print(f"Fetched {len(data)} days of data")
data["AAPL"].tail()

# Cell 3: Configure Strategy
strategy = MovingAverageCrossoverStrategy(short_window=20, long_window=50)
print(f"Strategy: {strategy.name}")
print(f"Config: {strategy.config}")

# Cell 4: Run Backtest
engine = BacktestEngine(initial_capital=100000)
results = engine.run(data["AAPL"], strategy, symbol="AAPL")

# Cell 5: Analytics
analytics = PerformanceAnalytics(results)
analytics.print_summary()
metrics = analytics.get_metrics()

# Cell 6: Visualizations
visualizer = Visualizer(results)
visualizer.plot_equity_curve(save=False, show=True)
visualizer.plot_signals(save=False, show=True)

# Cell 7: Trade Analysis
trades = results['trades']
print(f"Total trades: {len(trades[trades['type']=='BUY'])}")
trades[trades['type']=='SELL'].head()
```

### Interactive Analysis

```python
# Interactive parameter optimization
results_dict = {}

for short_w in [10, 20, 30]:
    for long_w in [40, 50, 60]:
        if short_w < long_w:
            strategy = MovingAverageCrossoverStrategy(short_w, long_w)
            engine = BacktestEngine()
            results = engine.run(data["AAPL"], strategy)
            
            analytics = PerformanceAnalytics(results)
            metrics = analytics.calculate_metrics()
            
            results_dict[f"MA_{short_w}_{long_w}"] = metrics['total_return']

# Plot results
import pandas as pd
pd.Series(results_dict).plot(kind='bar', figsize=(12, 6))
plt.title("Strategy Parameter Comparison")
plt.ylabel("Total Return")
plt.show()
```

## 📸 Sample Results

### Example Output (AAPL, 2022-2023, MA Crossover Strategy)

```
==============================================================
    BACKTEST PERFORMANCE SUMMARY
==============================================================

Strategy: MA_Crossover
Symbol: AAPL
Initial Capital: $100,000.00
Final Capital: $112,450.00

------------------------------------------------------------
RETURNS
------------------------------------------------------------
Total Return: 12.45%
Annualized Return: 11.87%

------------------------------------------------------------
RISK METRICS
------------------------------------------------------------
Sharpe Ratio: 0.892
Sortino Ratio: 1.234
Max Drawdown: -8.34%
Calmar Ratio: 1.423
Volatility: 18.23%

------------------------------------------------------------
TRADE STATISTICS
------------------------------------------------------------
Total Trades: 8
Winning Trades: 5
Losing Trades: 3
Win Rate: 62.50%
Profit Factor: 2.134
Average Win: $3,245.00
Average Loss: $-1,234.00
Largest Win: $5,678.00
Largest Loss: $-2,134.00
==============================================================
```

### Generated Visualizations

The framework generates the following charts (see `output/` directory):

1. **equity_curve.png** - Portfolio value over time with initial capital baseline
2. **drawdown.png** - Underwater equity showing peak-to-trough drawdowns
3. **returns_distribution.png** - Histogram and Q-Q plot of daily returns
4. **trading_signals.png** - Price chart with MA lines and buy/sell markers
5. **monthly_returns.png** - Heatmap showing monthly performance

> **Note**: After running `python main.py`, check the `output/` directory for all generated charts.

### File Structure After Running

```
backtest-engine/
├── output/
│   ├── equity_curve.png
│   ├── drawdown.png
│   ├── returns_distribution.png
│   ├── trading_signals.png
│   ├── monthly_returns.png
│   ├── metrics.csv
│   └── trades.csv
├── backtest.log
└── ...
```

## 🤝 Contributing

Contributions are welcome! Here are some ways you can contribute:

- Add new trading strategies
- Implement additional technical indicators
- Add new data sources
- Improve documentation
- Report bugs or suggest features

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For issues, questions, or suggestions:

1. Check the documentation above
2. Review example configurations in `config_example.yaml`
3. Examine the example script `main.py`
4. Open an issue on the repository

## 🎓 Learn More

### Recommended Reading

- **Technical Analysis**: "Technical Analysis of the Financial Markets" by John Murphy
- **Algorithmic Trading**: "Algorithmic Trading" by Ernie Chan
- **Python for Finance**: "Python for Finance" by Yves Hilpisch

### Next Steps

1. Run the example: `python main.py`
2. Try different strategies with various symbols
3. Experiment with parameters using the config file
4. Create your own custom strategy
5. Optimize parameters for better performance
6. Implement risk management techniques
7. Backtest on multiple time periods
8. Paper trade your strategies before going live

---

**Disclaimer**: This backtesting framework is for educational and research purposes only. Past performance does not guarantee future results. Always do your own research and never risk more than you can afford to lose. This is not financial advice.

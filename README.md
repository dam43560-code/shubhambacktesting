# Trading Strategies Framework

A flexible and extensible framework for implementing technical analysis-based trading strategies in Python. This framework provides a base `Strategy` class and several ready-to-use strategy implementations with configurable parameters.

## Features

- **Modular Design**: All strategies inherit from a base `Strategy` class
- **Configurable Parameters**: Easy parameter injection via configuration dictionaries
- **Multiple Strategies**: Pre-built strategies for common trading patterns
- **Technical Indicators**: Reusable indicator utilities (SMA, EMA, RSI, Bollinger Bands)
- **Signal Generation**: Consistent BUY/SELL/HOLD signal interface

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd <repository-directory>

# Install dependencies
pip install pandas numpy
```

## Project Structure

```
.
├── src/
│   ├── indicators/
│   │   ├── __init__.py
│   │   └── technical_indicators.py    # Technical indicator calculations
│   └── strategies/
│       ├── __init__.py
│       ├── base_strategy.py            # Base Strategy class
│       ├── sma_crossover.py            # SMA Crossover Strategy
│       ├── rsi_mean_reversion.py       # RSI Mean Reversion Strategy
│       ├── bollinger_bands.py          # Bollinger Bands Strategy
│       └── composite_strategy.py       # Multi-Indicator Composite Strategy
├── tests/
│   └── test_strategies.py              # Unit tests
├── examples/
│   └── demonstration.py                # Demonstration script
└── README.md
```

## Available Strategies

### 1. SMA Crossover Strategy

Generates buy signals when a fast moving average crosses above a slow moving average, and sell signals on the opposite crossover. Optionally includes a trend filter.

**Parameters:**
- `fast_window` (int): Period for fast moving average (default: 10)
- `slow_window` (int): Period for slow moving average (default: 30)
- `use_trend_filter` (bool): Enable trend filter (default: False)
- `trend_window` (int): Period for trend moving average (default: 100)

**Example Usage:**

```python
from src.strategies import SMACrossoverStrategy
import pandas as pd

# Load your data (must have 'close' column)
data = pd.DataFrame({
    'open': [...],
    'high': [...],
    'low': [...],
    'close': [...],
    'volume': [...]
})

# Configure strategy
config = {
    'fast_window': 10,
    'slow_window': 30,
    'use_trend_filter': True,
    'trend_window': 100
}

# Create and run strategy
strategy = SMACrossoverStrategy(config)
signals = strategy.generate_signals(data)

# Signals will be a Series of Signal.BUY, Signal.SELL, or Signal.HOLD
```

### 2. RSI Mean Reversion Strategy

Generates buy signals when RSI indicates oversold conditions and sell signals when overbought. Includes optional signal smoothing.

**Parameters:**
- `rsi_period` (int): Period for RSI calculation (default: 14)
- `oversold_threshold` (float): RSI level considered oversold (default: 30)
- `overbought_threshold` (float): RSI level considered overbought (default: 70)
- `use_smoothing` (bool): Enable signal smoothing (default: False)
- `smoothing_window` (int): Period for smoothing RSI (default: 3)
- `exit_at_midline` (bool): Exit positions when RSI crosses 50 (default: False)

**Example Usage:**

```python
from src.strategies import RSIMeanReversionStrategy

config = {
    'rsi_period': 14,
    'oversold_threshold': 25,
    'overbought_threshold': 75,
    'use_smoothing': True,
    'smoothing_window': 3,
    'exit_at_midline': False
}

strategy = RSIMeanReversionStrategy(config)
signals = strategy.generate_signals(data)
```

### 3. Bollinger Bands Strategy

Supports both breakout and mean reversion modes based on Bollinger Bands.

**Parameters:**
- `window` (int): Period for moving average and standard deviation (default: 20)
- `num_std_dev` (float): Number of standard deviations for bands (default: 2.0)
- `mode` (str): Strategy mode - 'breakout' or 'reversion' (default: 'reversion')
- `upper_multiplier` (float): Multiplier for upper band deviation (default: 2.0)
- `lower_multiplier` (float): Multiplier for lower band deviation (default: 2.0)
- `exit_at_middle` (bool): Exit positions at middle band (default: False)

**Example Usage:**

```python
from src.strategies import BollingerBandsStrategy

# Reversion mode - buy at lower band, sell at upper band
config_reversion = {
    'window': 20,
    'num_std_dev': 2.0,
    'mode': 'reversion',
    'exit_at_middle': True
}

strategy = BollingerBandsStrategy(config_reversion)
signals = strategy.generate_signals(data)

# Breakout mode - buy when breaking above upper band
config_breakout = {
    'window': 20,
    'num_std_dev': 2.0,
    'mode': 'breakout',
    'exit_at_middle': False
}

strategy_breakout = BollingerBandsStrategy(config_breakout)
signals_breakout = strategy_breakout.generate_signals(data)
```

### 4. Composite Multi-Indicator Strategy

Combines multiple indicators (SMA trend, RSI filter, Bollinger Bands confirmation) with configurable weighting and conditions.

**Parameters:**
- `sma_fast_window` (int): Fast SMA period (default: 10)
- `sma_slow_window` (int): Slow SMA period (default: 30)
- `sma_weight` (float): Weight for SMA indicator (default: 0.33)
- `rsi_period` (int): RSI period (default: 14)
- `rsi_oversold` (float): RSI oversold threshold (default: 30)
- `rsi_overbought` (float): RSI overbought threshold (default: 70)
- `rsi_weight` (float): Weight for RSI indicator (default: 0.33)
- `bb_window` (int): Bollinger Bands window (default: 20)
- `bb_num_std` (float): Bollinger Bands standard deviations (default: 2.0)
- `bb_weight` (float): Weight for Bollinger Bands indicator (default: 0.34)
- `signal_threshold` (float): Threshold for generating signals (default: 0.5)
- `require_all` (bool): Require all indicators to agree (default: False)

**Example Usage:**

```python
from src.strategies import CompositeStrategy

# Balanced weighting with majority voting
config_balanced = {
    'sma_weight': 0.33,
    'rsi_weight': 0.33,
    'bb_weight': 0.34,
    'signal_threshold': 0.5,
    'require_all': False
}

strategy = CompositeStrategy(config_balanced)
signals = strategy.generate_signals(data)

# Trend-focused with higher threshold
config_trend = {
    'sma_weight': 0.5,
    'rsi_weight': 0.25,
    'bb_weight': 0.25,
    'signal_threshold': 0.6,
    'require_all': False
}

strategy_trend = CompositeStrategy(config_trend)
signals_trend = strategy_trend.generate_signals(data)

# Conservative approach - all indicators must agree
config_conservative = {
    'sma_weight': 0.33,
    'rsi_weight': 0.33,
    'bb_weight': 0.34,
    'require_all': True
}

strategy_conservative = CompositeStrategy(config_conservative)
signals_conservative = strategy_conservative.generate_signals(data)
```

## Creating Custom Strategies

You can easily create custom strategies by inheriting from the base `Strategy` class:

```python
from src.strategies import Strategy, Signal
from src.indicators import calculate_sma
import pandas as pd

class MyCustomStrategy(Strategy):
    """My custom trading strategy."""
    
    def _validate_config(self):
        """Validate configuration parameters."""
        window = self.get_parameter('window', 20)
        if window <= 0:
            raise ValueError("window must be positive")
    
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """Generate trading signals."""
        close_prices = data['close']
        window = self.get_parameter('window', 20)
        
        # Your custom logic here
        sma = calculate_sma(close_prices, window)
        signals = pd.Series(Signal.HOLD, index=data.index)
        
        # Example: Buy when price crosses above SMA
        signals[close_prices > sma] = Signal.BUY
        signals[close_prices < sma] = Signal.SELL
        
        return signals

# Use your custom strategy
config = {'window': 20}
strategy = MyCustomStrategy(config)
signals = strategy.generate_signals(data)
```

## Data Format

All strategies expect a pandas DataFrame with the following columns:
- `open`: Opening price
- `high`: Highest price in the period
- `low`: Lowest price in the period
- `close`: Closing price (required by all strategies)
- `volume`: Trading volume

The DataFrame index should be a DatetimeIndex for time-series data.

```python
import pandas as pd
from datetime import datetime, timedelta

# Example data format
dates = pd.date_range(end=datetime.now(), periods=100, freq='D')
data = pd.DataFrame({
    'open': [...],
    'high': [...],
    'low': [...],
    'close': [...],
    'volume': [...]
}, index=dates)
```

## Running Tests

```bash
# Run unit tests
python -m unittest tests/test_strategies.py

# Run with verbose output
python -m unittest tests/test_strategies.py -v
```

## Running the Demonstration

```bash
# Run the demonstration script
python examples/demonstration.py
```

This will show signal statistics for each strategy with various configurations.

## Signal Output

All strategies return a pandas Series with `Signal` enum values:
- `Signal.BUY`: Buy signal (value: 1)
- `Signal.SELL`: Sell signal (value: -1)
- `Signal.HOLD`: No signal (value: 0)

```python
from src.strategies import Signal

# Process signals
for date, signal in signals.items():
    if signal == Signal.BUY:
        print(f"{date}: BUY")
    elif signal == Signal.SELL:
        print(f"{date}: SELL")
    # HOLD signals typically don't require action
```

## Technical Indicators

The framework includes reusable technical indicator functions:

```python
from src.indicators import (
    calculate_sma,
    calculate_ema,
    calculate_rsi,
    calculate_bollinger_bands
)
import pandas as pd

# Simple Moving Average
sma = calculate_sma(data['close'], window=20)

# Exponential Moving Average
ema = calculate_ema(data['close'], span=12)

# Relative Strength Index
rsi = calculate_rsi(data['close'], period=14)

# Bollinger Bands
upper, middle, lower = calculate_bollinger_bands(
    data['close'], 
    window=20, 
    num_std=2.0
)
```

## Best Practices

1. **Backtesting**: Always backtest strategies on historical data before live trading
2. **Parameter Optimization**: Use proper validation sets to avoid overfitting
3. **Risk Management**: Implement stop-losses and position sizing
4. **Data Quality**: Ensure clean, high-quality input data
5. **Transaction Costs**: Account for slippage and commissions in real trading

## Contributing

Contributions are welcome! Please ensure:
- All new strategies inherit from the base `Strategy` class
- Add appropriate docstrings and type hints
- Include unit tests for new functionality
- Update this README with usage examples

## License

This project is provided as-is for educational and development purposes.

## Disclaimer

This framework is for educational and research purposes only. Trading financial instruments involves substantial risk. Past performance does not guarantee future results. Always do your own research and consider consulting with a financial advisor before making investment decisions.

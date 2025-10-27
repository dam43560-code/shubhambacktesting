# Backtester

A comprehensive Python backtesting framework with robust data management and event-driven execution engine.

## Features

### Data Management
- **Data Fetching**: Fetch and cache market data from yfinance
- **Multiple Intervals**: Support for daily, hourly, 15-minute, and other timeframes
- **Smart Caching**: Automatic caching with TTL-based validation
- **Data Cleaning**: Automatic handling of duplicates, gaps, and missing data
- **Flexible API**: Multiple ways to specify time ranges (start/end, lookback, period)

### Backtesting Engine
- **Event-Driven Architecture**: Market data events, signals, orders, and fills
- **Multi-Strategy Support**: Run multiple strategies simultaneously
- **Portfolio Management**: Shared or isolated portfolio modes
- **Realistic Execution**: Configurable slippage, latency, and partial fills
- **Transaction Costs**: Per-trade fees and percentage-based commissions
- **Comprehensive Results**: Trade logs, equity curves, P&L tracking

## Installation

```bash
pip install -r requirements.txt
```

### Dependencies

- `pandas` - Data manipulation and analysis
- `yfinance` - Yahoo Finance market data downloader
- `pyarrow` - Parquet file format support (for efficient caching)

## Quick Start

```python
from backtester.data import DataManager

# Initialize the data manager
dm = DataManager(cache_dir="./data_cache")

# Fetch gold futures data for 2023
df = dm.get_data(
    ticker="GC=F",
    interval="1d",
    start="2023-01-01",
    end="2023-12-31"
)

print(df.head())
```

## Data Module

### Overview

The data module (`backtester/data/`) provides a robust data management system that wraps yfinance with intelligent caching and data cleaning capabilities.

### DataManager Class

The `DataManager` class is the main interface for fetching market data.

#### Initialization

```python
from backtester.data import DataManager

dm = DataManager(
    cache_dir="./data_cache",      # Directory for cached files
    cache_ttl_hours=24,             # Cache time-to-live in hours
    max_gap_fill_size=3,            # Maximum consecutive NaNs to fill
    max_missing_threshold=0.05      # Alert threshold for missing data (5%)
)
```

#### Fetching Data

The `get_data()` method provides multiple ways to fetch data:

**Using start and end dates:**
```python
df = dm.get_data(
    ticker="GC=F",
    interval="1d",
    start="2023-01-01",
    end="2023-12-31"
)
```

**Using lookback window:**
```python
# Fetch last 30 days
df = dm.get_data(
    ticker="GC=F",
    interval="1d",
    lookback_days=30
)
```

**Using period:**
```python
# Fetch last 6 months
df = dm.get_data(
    ticker="GC=F",
    interval="1d",
    period="6mo"
)
```

**Different intervals:**
```python
# Daily data
df_daily = dm.get_data("GC=F", interval="1d", period="1y")

# Hourly data
df_hourly = dm.get_data("GC=F", interval="1h", period="1mo")

# 15-minute data
df_15m = dm.get_data("GC=F", interval="15m", lookback_days=7)
```

#### Supported Intervals

- `1m`, `2m`, `5m`, `15m`, `30m` - Minute intervals
- `60m`, `90m`, `1h` - Hourly intervals
- `1d`, `5d` - Daily intervals
- `1wk` - Weekly
- `1mo`, `3mo` - Monthly

#### Force Refresh

To bypass the cache and fetch fresh data:

```python
df = dm.get_data(
    ticker="GC=F",
    interval="1d",
    period="1mo",
    force_refresh=True
)
```

### Caching System

The DataManager automatically caches fetched data as Parquet files. The cache key is generated from:
- Ticker symbol
- Interval
- Start date
- End date

Cache files are validated based on their age. If a file is older than `cache_ttl_hours`, fresh data will be fetched.

#### Cache Management

**View cache information:**
```python
cache_info = dm.get_cache_info()
print(cache_info)
```

**Clear all cache:**
```python
dm.clear_cache()
```

**Clear cache for specific ticker:**
```python
dm.clear_cache(ticker="GC=F")
```

### Data Cleaning

The DataManager automatically cleans fetched data:

1. **Removes duplicates**: Keeps first occurrence of duplicate timestamps
2. **Sorts index**: Ensures datetime index is in ascending order
3. **Fills small gaps**: Forward/backward fills gaps up to `max_gap_fill_size`
4. **Alerts on large gaps**: Logs warnings when missing data exceeds `max_missing_threshold`
5. **Standardizes columns**: Ensures consistent column naming (Open, High, Low, Close, Volume)

### Output Format

The returned DataFrame has:
- **Index**: DatetimeIndex with timestamps
- **Columns**: Open, High, Low, Close, Volume (OHLCV)

```python
df = dm.get_data("GC=F", period="1mo")

# DataFrame structure:
#                     Open     High      Low    Close     Volume
# 2024-01-01      1950.2   1965.4   1948.1   1962.3   125000
# 2024-01-02      1962.5   1978.9   1960.0   1975.2   142000
# ...
```

## Examples

Run the example script to see the DataManager in action:

```bash
python examples/fetch_gold_data.py
```

This script demonstrates:
- Fetching data with different intervals
- Using cache for subsequent calls
- Different time specification methods
- Cache inspection and management
- Force refresh functionality

## Testing

Run the test suite:

```bash
python -m pytest tests/
```

Or with unittest:

```bash
python -m unittest discover tests/
```

### Test Coverage

The test suite includes:
- Cache key generation and validation
- Data fetching from yfinance (mocked)
- Data cleaning (duplicates, gaps, sorting)
- Cache storage and retrieval
- Force refresh functionality
- Cache management (clear, info)
- Error handling (invalid intervals, missing data)

## Usage Patterns

### Basic Usage

```python
from backtester.data import DataManager

dm = DataManager()

# Fetch and print gold data
df = dm.get_data("GC=F", period="1y")
print(f"Fetched {len(df)} records")
print(df.tail())
```

### With Custom Cache Settings

```python
from backtester.data import DataManager

# Cache for 12 hours, fill gaps up to 5 rows
dm = DataManager(
    cache_dir="./my_cache",
    cache_ttl_hours=12,
    max_gap_fill_size=5
)

df = dm.get_data("GC=F", lookback_days=90)
```

### Multiple Tickers

```python
from backtester.data import DataManager

dm = DataManager()

tickers = ["GC=F", "SI=F", "CL=F"]  # Gold, Silver, Crude Oil
data = {}

for ticker in tickers:
    data[ticker] = dm.get_data(ticker, period="6mo")
    print(f"{ticker}: {len(data[ticker])} records")
```

### Data Analysis

```python
from backtester.data import DataManager
import matplotlib.pyplot as plt

dm = DataManager()

# Fetch gold data
df = dm.get_data("GC=F", period="1y")

# Calculate returns
df['Returns'] = df['Close'].pct_change()

# Calculate moving averages
df['MA20'] = df['Close'].rolling(20).mean()
df['MA50'] = df['Close'].rolling(50).mean()

# Plot
df[['Close', 'MA20', 'MA50']].plot(figsize=(12, 6))
plt.title('Gold Futures - GC=F')
plt.ylabel('Price')
plt.show()
```

## Backtesting Engine

### Quick Start

```python
from backtester.data import DataManager
from backtester.engine import BacktestEngine, EngineConfig
from backtester.strategy import BaseStrategy

# Fetch data
dm = DataManager()
data = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31")

# Configure engine with realistic costs
config = EngineConfig(
    initial_capital=100000,
    commission_pct=0.001,      # 0.1% commission
    per_trade_fee=2.0,          # $2 per trade
    fixed_slippage_pct=0.0005   # 0.05% slippage
)

# Create and run backtest
engine = BacktestEngine(config)
engine.register_strategy("my_strategy", MyStrategy("my_strategy"))
results = engine.run(data, symbols=["GC=F"])

# View results
print(results['summary'])
print(results['trades'])
print(results['equity_curve'])
```

### Multi-Strategy Backtesting

#### Shared Portfolio Mode
Multiple strategies trading from one account:

```python
config = EngineConfig(
    initial_capital=100000,
    portfolio_mode="shared"
)

engine = BacktestEngine(config)
engine.register_strategy("strategy1", Strategy1("strategy1"))
engine.register_strategy("strategy2", Strategy2("strategy2"))

results = engine.run(data, symbols=["GC=F"])
```

#### Isolated Portfolio Mode
Each strategy with its own capital:

```python
config = EngineConfig(
    initial_capital=100000,
    portfolio_mode="isolated",
    strategy_allocations={
        "strategy1": 40000,
        "strategy2": 40000,
        "strategy3": 20000
    }
)

engine = BacktestEngine(config)
# Register strategies...
results = engine.run(data, symbols=["GC=F"])
```

### Creating a Strategy

```python
from backtester.strategy import BaseStrategy
from backtester.engine.events import MarketDataEvent, SignalEvent, OrderEvent
import uuid

class SimpleStrategy(BaseStrategy):
    def __init__(self, strategy_id: str):
        super().__init__(strategy_id)
        self.position = 0
    
    def on_market_data(self, event: MarketDataEvent):
        # Generate trading signal
        if self.should_buy(event):
            return SignalEvent(
                timestamp=event.timestamp,
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                signal_type="BUY",
                strength=1.0
            )
        return None
    
    def on_signal(self, event: SignalEvent):
        # Convert signal to order
        if event.signal_type == "BUY":
            return OrderEvent(
                timestamp=event.timestamp,
                order_id=str(uuid.uuid4()),
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                order_type="market",
                side="buy",
                quantity=10
            )
        return None
    
    def on_fill(self, event: FillEvent):
        # Update position
        if event.side == "buy":
            self.position += event.quantity
        else:
            self.position -= event.quantity
```

### Running Examples

```bash
# Run comprehensive demo
python examples/backtest_demo.py

# View sample strategies
python examples/sample_strategies.py
```

For detailed engine documentation, see [`backtester/engine/README.md`](backtester/engine/README.md).

## Architecture

```
backtester/
├── __init__.py
├── data/
│   ├── __init__.py
│   └── data_manager.py       # Data fetching and caching
├── engine/
│   ├── __init__.py
│   ├── engine.py             # Main backtest engine
│   ├── events.py             # Event system
│   ├── order.py              # Order management
│   ├── portfolio.py          # Portfolio tracking
│   ├── cost_model.py         # Transaction costs
│   ├── fill_model.py         # Order execution simulation
│   ├── config.py             # Engine configuration
│   └── README.md             # Detailed engine docs
└── strategy/
    ├── __init__.py
    └── base_strategy.py      # Strategy interface

tests/
├── __init__.py
├── test_data_manager.py      # Data module tests
└── test_engine.py            # Engine tests

examples/
├── fetch_gold_data.py        # Data fetching examples
├── backtest_demo.py          # Comprehensive engine demo
└── sample_strategies.py      # Example strategies
```

## Error Handling

The DataManager handles common errors gracefully:

**Invalid interval:**
```python
# Raises ValueError with valid intervals
dm.get_data("GC=F", interval="invalid")
```

**No data available:**
```python
# Raises ValueError if yfinance returns empty DataFrame
dm.get_data("INVALID_TICKER", period="1mo")
```

**Missing parameters:**
```python
# Raises ValueError if time range not specified
dm.get_data("GC=F")  # Must provide start/end, period, or lookback_days
```

## Logging

The DataManager uses Python's logging module. Enable logging to see detailed information:

```python
import logging

logging.basicConfig(level=logging.INFO)

dm = DataManager()
df = dm.get_data("GC=F", period="1mo")
# Output:
# INFO:backtester.data.data_manager:Fetching GC=F data from yfinance (interval=1d)
# INFO:backtester.data.data_manager:Cleaning data: 21 rows before cleaning
# INFO:backtester.data.data_manager:Data cleaned: 21 rows after cleaning
# INFO:backtester.data.data_manager:Caching data to: GC=F_1d_12345678.parquet
```

## Performance Considerations

1. **First Fetch**: Takes time to download from yfinance (depends on data range and interval)
2. **Cached Fetch**: Nearly instant - reads from local Parquet file
3. **Cache Size**: Parquet files are compact - typically 10-100 KB for daily data
4. **Intervals**: Smaller intervals (1m, 5m) generate larger cache files and take longer to fetch

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please ensure:
- All tests pass
- New features include tests
- Code follows existing style conventions
- Docstrings are complete

## Support

For issues, questions, or feature requests, please open an issue on the repository.

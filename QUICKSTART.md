# Quick Start Guide

## Installation

```bash
pip install -r requirements.txt
```

## Basic Usage

```python
from backtester.data import DataManager

# Initialize
dm = DataManager(cache_dir="./data_cache")

# Fetch gold futures data
df = dm.get_data("GC=F", period="1y")

print(df.head())
```

## Common Use Cases

### Fetch with Date Range
```python
df = dm.get_data(
    ticker="GC=F",
    interval="1d",
    start="2023-01-01",
    end="2023-12-31"
)
```

### Fetch with Lookback
```python
# Last 30 days
df = dm.get_data("GC=F", lookback_days=30)
```

### Different Intervals
```python
# Daily
df_daily = dm.get_data("GC=F", interval="1d", period="1mo")

# Hourly
df_hourly = dm.get_data("GC=F", interval="1h", period="1mo")

# 15-minute
df_15m = dm.get_data("GC=F", interval="15m", lookback_days=7)
```

### Cache Management
```python
# View cache info
info = dm.get_cache_info()
print(info)

# Clear all cache
dm.clear_cache()

# Clear specific ticker
dm.clear_cache(ticker="GC=F")

# Force refresh
df = dm.get_data("GC=F", period="1mo", force_refresh=True)
```

## Run Examples

```bash
# Simple example
python examples/simple_example.py

# Comprehensive example
python examples/fetch_gold_data.py
```

## Run Tests

```bash
pytest tests/
```

## Key Features

- ✅ Automatic caching with Parquet files
- ✅ Configurable TTL for cache validation
- ✅ Data cleaning (duplicates, gaps, sorting)
- ✅ Multiple interval support (1m, 5m, 15m, 1h, 1d, etc.)
- ✅ Flexible time specifications (start/end, period, lookback)
- ✅ Cache management utilities
- ✅ Comprehensive logging

## Supported Tickers

Any ticker supported by yfinance, including:
- `GC=F` - Gold Futures
- `SI=F` - Silver Futures
- `CL=F` - Crude Oil Futures
- `ES=F` - E-mini S&P 500 Futures
- Regular stocks: `AAPL`, `MSFT`, etc.

## Configuration Options

```python
dm = DataManager(
    cache_dir="./data_cache",      # Cache directory
    cache_ttl_hours=24,             # Cache TTL (hours)
    max_gap_fill_size=3,            # Max consecutive NaNs to fill
    max_missing_threshold=0.05      # Alert threshold (5%)
)
```

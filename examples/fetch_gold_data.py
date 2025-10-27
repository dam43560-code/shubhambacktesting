#!/usr/bin/env python3
"""
Example script demonstrating the DataManager functionality.

This script shows how to:
1. Initialize the DataManager
2. Fetch gold futures (GC=F) data with various parameters
3. Use caching for subsequent calls
4. Handle different intervals and time periods
5. Inspect cache information
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backtester.data import DataManager


def main():
    print("=" * 70)
    print("Gold Futures (GC=F) Data Fetch Example")
    print("=" * 70)
    print()
    
    dm = DataManager(cache_dir="./data_cache", cache_ttl_hours=24)
    
    print("1. Fetching daily gold data for 2023...")
    print("-" * 70)
    df_daily = dm.get_data(
        ticker="GC=F",
        interval="1d",
        start="2023-01-01",
        end="2023-12-31"
    )
    print(f"Retrieved {len(df_daily)} daily records")
    print(f"Date range: {df_daily.index.min()} to {df_daily.index.max()}")
    print(f"\nFirst 5 rows:")
    print(df_daily.head())
    print(f"\nBasic statistics:")
    print(df_daily['Close'].describe())
    print()
    
    print("2. Fetching the same data again (should use cache)...")
    print("-" * 70)
    df_daily_cached = dm.get_data(
        ticker="GC=F",
        interval="1d",
        start="2023-01-01",
        end="2023-12-31"
    )
    print(f"Retrieved {len(df_daily_cached)} records from cache")
    print()
    
    print("3. Fetching hourly data for the last 7 days...")
    print("-" * 70)
    df_hourly = dm.get_data(
        ticker="GC=F",
        interval="1h",
        lookback_days=7
    )
    print(f"Retrieved {len(df_hourly)} hourly records")
    if not df_hourly.empty:
        print(f"Date range: {df_hourly.index.min()} to {df_hourly.index.max()}")
        print(f"\nLast 5 rows:")
        print(df_hourly.tail())
    print()
    
    print("4. Fetching 15-minute data for the last 2 days...")
    print("-" * 70)
    try:
        df_15m = dm.get_data(
            ticker="GC=F",
            interval="15m",
            lookback_days=2
        )
        print(f"Retrieved {len(df_15m)} 15-minute records")
        if not df_15m.empty:
            print(f"Date range: {df_15m.index.min()} to {df_15m.index.max()}")
    except Exception as e:
        print(f"Note: 15m data may not be available - {e}")
    print()
    
    print("5. Fetching data using period parameter...")
    print("-" * 70)
    df_period = dm.get_data(
        ticker="GC=F",
        interval="1d",
        period="6mo"
    )
    print(f"Retrieved {len(df_period)} records for 6 months")
    if not df_period.empty:
        print(f"Date range: {df_period.index.min()} to {df_period.index.max()}")
    print()
    
    print("6. Cache information...")
    print("-" * 70)
    cache_info = dm.get_cache_info()
    if not cache_info.empty:
        print(f"Total cache files: {len(cache_info)}")
        print(f"Total cache size: {cache_info['size_mb'].sum():.2f} MB")
        print("\nCache details:")
        print(cache_info.to_string(index=False))
    else:
        print("No cache files found")
    print()
    
    print("7. Force refresh example...")
    print("-" * 70)
    df_refreshed = dm.get_data(
        ticker="GC=F",
        interval="1d",
        period="1mo",
        force_refresh=True
    )
    print(f"Fetched fresh data: {len(df_refreshed)} records")
    print()
    
    print("=" * 70)
    print("Example completed successfully!")
    print("=" * 70)
    print()
    print("Key features demonstrated:")
    print("✓ Fetching data with different intervals (1d, 1h, 15m)")
    print("✓ Using different time specifications (start/end, lookback, period)")
    print("✓ Automatic caching and cache reuse")
    print("✓ Cache management and inspection")
    print("✓ Force refresh to update stale data")
    print()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Simple example demonstrating basic DataManager usage.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from backtester.data import DataManager


def main():
    print("Simple DataManager Example")
    print("-" * 50)
    
    dm = DataManager(cache_dir="./data_cache")
    
    print("\nFetching gold futures data for the past year...")
    df = dm.get_data(
        ticker="GC=F",
        interval="1d",
        period="1y"
    )
    
    print(f"\nFetched {len(df)} records")
    print(f"Date range: {df.index.min().date()} to {df.index.max().date()}")
    
    print("\nFirst 5 rows:")
    print(df.head())
    
    print("\nLast 5 rows:")
    print(df.tail())
    
    print("\nClose price statistics:")
    print(f"  Mean:   ${df['Close'].mean():.2f}")
    print(f"  Min:    ${df['Close'].min():.2f}")
    print(f"  Max:    ${df['Close'].max():.2f}")
    print(f"  Std:    ${df['Close'].std():.2f}")
    
    print("\nFetching again (should use cache)...")
    df2 = dm.get_data(
        ticker="GC=F",
        interval="1d",
        period="1y"
    )
    print(f"Retrieved {len(df2)} records from cache")
    
    print("\nDone!")


if __name__ == "__main__":
    main()

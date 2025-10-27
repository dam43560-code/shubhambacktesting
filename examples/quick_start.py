"""
Quick start example for visualization module.

This is a minimal example showing basic usage of the visualization functions.
"""

import numpy as np
import pandas as pd
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from visualization import (
    plot_equity_curve,
    plot_drawdown,
    plot_price_with_trades,
)


def main():
    """Minimal example with generated data."""
    
    # Generate simple sample data
    np.random.seed(123)
    n_days = 100
    
    # Create dates
    dates = pd.date_range('2023-01-01', periods=n_days, freq='D')
    
    # Generate equity curve (starting at 10,000)
    returns = np.random.randn(n_days) * 0.02 + 0.001
    equity = 10000 * np.cumprod(1 + returns)
    
    # Generate price data
    prices = 100 * np.cumprod(1 + np.random.randn(n_days) * 0.015 + 0.0005)
    
    # Generate some trade signals
    buy_signals = [10, 30, 60, 80]
    sell_signals = [20, 45, 70, 90]
    
    print("Creating visualizations...")
    print()
    
    # 1. Equity Curve
    print("1. Equity Curve")
    fig1 = plot_equity_curve(
        equity_data=equity,
        dates=dates,
        title="Simple Equity Curve Example"
    )
    print("   ✓ Created")
    
    # 2. Drawdown Chart
    print("2. Drawdown Chart")
    fig2 = plot_drawdown(
        equity_data=equity,
        dates=dates,
        title="Simple Drawdown Example"
    )
    print("   ✓ Created")
    
    # 3. Price with Trades
    print("3. Price Chart with Trades")
    fig3 = plot_price_with_trades(
        price_data=prices,
        dates=dates,
        buy_signals=buy_signals,
        sell_signals=sell_signals,
        title="Simple Price Chart Example"
    )
    print("   ✓ Created")
    
    print()
    print("All visualizations created successfully!")
    print("Note: Use save_path parameter to save charts to disk")
    print()
    print("Example:")
    print("  fig = plot_equity_curve(equity, dates, save_path='my_chart.png')")


if __name__ == "__main__":
    main()

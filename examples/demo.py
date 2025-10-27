"""
Demo script for visualization module.

This script demonstrates all visualization functions with sample data,
generating clean charts saved to disk.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from visualization import (
    plot_equity_curve,
    plot_drawdown,
    plot_monthly_returns_heatmap,
    plot_strategy_comparison,
    plot_price_with_trades,
    create_dashboard,
)


def generate_sample_data(n_days=252):
    """Generate sample trading data for demonstration."""
    np.random.seed(42)
    
    # Generate dates
    start_date = datetime(2022, 1, 1)
    dates = pd.date_range(start=start_date, periods=n_days, freq='D')
    
    # Generate price data with trend and volatility
    price = 100
    prices = []
    for i in range(n_days):
        price = price * (1 + np.random.randn() * 0.02 + 0.0003)
        prices.append(price)
    
    prices = np.array(prices)
    
    # Generate equity curve (strategy performance)
    equity = 10000
    equity_curve = []
    returns = []
    
    for i in range(n_days):
        # Simulate strategy returns with slight edge
        daily_return = np.random.randn() * 0.015 + 0.0005
        returns.append(daily_return)
        equity = equity * (1 + daily_return)
        equity_curve.append(equity)
    
    equity_curve = np.array(equity_curve)
    returns = np.array(returns)
    
    # Generate trade signals (simplified)
    buy_signals = np.zeros(n_days, dtype=bool)
    sell_signals = np.zeros(n_days, dtype=bool)
    
    # Generate some random trades
    trade_frequency = 20
    for i in range(10, n_days - 10, trade_frequency):
        if i < n_days:
            buy_signals[i] = True
        if i + 10 < n_days:
            sell_signals[i + 10] = True
    
    # Generate moving averages as indicators
    sma_20 = pd.Series(prices).rolling(window=20, min_periods=1).mean().values
    sma_50 = pd.Series(prices).rolling(window=50, min_periods=1).mean().values
    
    # Generate benchmark (buy and hold)
    benchmark = 10000 * (prices / prices[0])
    
    # Generate multiple strategies for comparison
    strategy_a = equity_curve
    strategy_b = 10000 * np.cumprod(1 + np.random.randn(n_days) * 0.012 + 0.0004)
    strategy_c = 10000 * np.cumprod(1 + np.random.randn(n_days) * 0.018 + 0.0003)
    
    return {
        'dates': dates,
        'prices': prices,
        'equity_curve': equity_curve,
        'returns': returns,
        'buy_signals': buy_signals,
        'sell_signals': sell_signals,
        'sma_20': sma_20,
        'sma_50': sma_50,
        'benchmark': benchmark,
        'strategies': {
            'Strategy A': strategy_a,
            'Strategy B': strategy_b,
            'Strategy C': strategy_c,
        }
    }


def main():
    """Run demonstration of all visualization functions."""
    print("=" * 60)
    print("Visualization Module Demo")
    print("=" * 60)
    print()
    
    # Create output directory
    output_dir = os.path.join(os.path.dirname(__file__), 'output')
    os.makedirs(output_dir, exist_ok=True)
    print(f"Output directory: {output_dir}")
    print()
    
    # Generate sample data
    print("Generating sample data...")
    data = generate_sample_data(n_days=365)
    print(f"✓ Generated {len(data['dates'])} days of sample data")
    print()
    
    # 1. Equity Curve
    print("1. Generating Equity Curve...")
    fig1 = plot_equity_curve(
        equity_data=data['equity_curve'],
        dates=data['dates'],
        benchmark=data['benchmark'],
        title="Strategy Equity Curve vs Benchmark",
        theme="default",
        save_path=os.path.join(output_dir, '01_equity_curve.png'),
        dpi=150
    )
    print(f"   ✓ Saved: 01_equity_curve.png")
    
    # 2. Drawdown Chart
    print("2. Generating Drawdown Chart...")
    fig2 = plot_drawdown(
        equity_data=data['equity_curve'],
        dates=data['dates'],
        title="Strategy Drawdown Analysis",
        theme="default",
        save_path=os.path.join(output_dir, '02_drawdown.png'),
        dpi=150
    )
    print(f"   ✓ Saved: 02_drawdown.png")
    
    # 3. Monthly Returns Heatmap
    print("3. Generating Monthly Returns Heatmap...")
    fig3 = plot_monthly_returns_heatmap(
        returns_data=data['returns'],
        dates=data['dates'],
        title="Monthly Returns Heatmap",
        theme="default",
        save_path=os.path.join(output_dir, '03_monthly_heatmap.png'),
        dpi=150
    )
    print(f"   ✓ Saved: 03_monthly_heatmap.png")
    
    # 4. Strategy Comparison
    print("4. Generating Strategy Comparison...")
    fig4 = plot_strategy_comparison(
        strategies_data=data['strategies'],
        dates=data['dates'],
        title="Multi-Strategy Performance Comparison",
        theme="default",
        save_path=os.path.join(output_dir, '04_strategy_comparison.png'),
        dpi=150
    )
    print(f"   ✓ Saved: 04_strategy_comparison.png")
    
    # 5. Price Chart with Trades
    print("5. Generating Price Chart with Trade Signals...")
    fig5 = plot_price_with_trades(
        price_data=data['prices'],
        dates=data['dates'],
        buy_signals=data['buy_signals'],
        sell_signals=data['sell_signals'],
        indicators={'SMA 20': data['sma_20'], 'SMA 50': data['sma_50']},
        title="Price Chart with Entry/Exit Points and Indicators",
        theme="default",
        save_path=os.path.join(output_dir, '05_price_with_trades.png'),
        dpi=150
    )
    print(f"   ✓ Saved: 05_price_with_trades.png")
    
    # 6. Comprehensive Dashboard
    print("6. Generating Comprehensive Dashboard...")
    fig6 = create_dashboard(
        equity_data=data['equity_curve'],
        returns_data=data['returns'],
        dates=data['dates'],
        price_data=data['prices'],
        buy_signals=data['buy_signals'],
        sell_signals=data['sell_signals'],
        theme="default",
        save_path=os.path.join(output_dir, '06_dashboard.png'),
        dpi=150
    )
    print(f"   ✓ Saved: 06_dashboard.png")
    
    # 7. Different themes demonstration
    print("7. Generating charts with different themes...")
    themes = ['dark', 'light', 'colorblind']
    for theme in themes:
        fig = plot_equity_curve(
            equity_data=data['equity_curve'],
            dates=data['dates'],
            title=f"Equity Curve - {theme.capitalize()} Theme",
            theme=theme,
            save_path=os.path.join(output_dir, f'07_equity_{theme}_theme.png'),
            dpi=150
        )
        print(f"   ✓ Saved: 07_equity_{theme}_theme.png")
    
    print()
    print("=" * 60)
    print("Demo completed successfully!")
    print(f"All charts saved to: {output_dir}")
    print("=" * 60)
    
    # Display summary statistics
    print()
    print("Summary Statistics:")
    print("-" * 60)
    
    total_return = (data['equity_curve'][-1] / data['equity_curve'][0] - 1) * 100
    print(f"Total Return: {total_return:.2f}%")
    
    running_max = np.maximum.accumulate(data['equity_curve'])
    drawdown = (data['equity_curve'] - running_max) / running_max * 100
    max_drawdown = np.min(drawdown)
    print(f"Max Drawdown: {max_drawdown:.2f}%")
    
    daily_returns = np.diff(data['equity_curve']) / data['equity_curve'][:-1]
    sharpe_ratio = np.mean(daily_returns) / np.std(daily_returns) * np.sqrt(252)
    print(f"Sharpe Ratio (approx): {sharpe_ratio:.2f}")
    
    print(f"Number of Trades: {np.sum(data['buy_signals'])}")
    print("-" * 60)


if __name__ == "__main__":
    main()

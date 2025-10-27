"""
Demonstration script for trading strategies.

This script shows how to use each strategy with sample data
and visualize the generated signals.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.strategies import (
    SMACrossoverStrategy,
    RSIMeanReversionStrategy,
    BollingerBandsStrategy,
    CompositeStrategy,
    Signal,
)


def generate_sample_data(n_periods: int = 200, seed: int = 42) -> pd.DataFrame:
    """Generate sample OHLCV data with realistic price movement."""
    np.random.seed(seed)
    
    dates = pd.date_range(end=datetime.now(), periods=n_periods, freq='D')
    
    base_price = 100
    prices = [base_price]
    
    for _ in range(n_periods - 1):
        change = np.random.randn() * 2
        prices.append(prices[-1] + change)
    
    close_prices = np.array(prices)
    high_prices = close_prices + np.random.rand(n_periods) * 2
    low_prices = close_prices - np.random.rand(n_periods) * 2
    open_prices = close_prices + np.random.randn(n_periods) * 1
    volume = np.random.randint(1000000, 5000000, n_periods)
    
    return pd.DataFrame({
        'open': open_prices,
        'high': high_prices,
        'low': low_prices,
        'close': close_prices,
        'volume': volume
    }, index=dates)


def print_signal_summary(name: str, signals: pd.Series):
    """Print summary statistics for generated signals."""
    buy_count = (signals == Signal.BUY).sum()
    sell_count = (signals == Signal.SELL).sum()
    hold_count = (signals == Signal.HOLD).sum()
    
    print(f"\n{name} Signal Summary:")
    print(f"  BUY signals:  {buy_count}")
    print(f"  SELL signals: {sell_count}")
    print(f"  HOLD signals: {hold_count}")
    print(f"  Total periods: {len(signals)}")


def demonstrate_sma_crossover():
    """Demonstrate SMA Crossover Strategy."""
    print("\n" + "="*60)
    print("SMA Crossover Strategy Demonstration")
    print("="*60)
    
    data = generate_sample_data(200)
    
    print("\n1. Basic Configuration (no trend filter):")
    config1 = {
        'fast_window': 10,
        'slow_window': 30,
        'use_trend_filter': False
    }
    strategy1 = SMACrossoverStrategy(config1)
    signals1 = strategy1.generate_signals(data)
    print_signal_summary("Basic SMA Crossover", signals1)
    
    print("\n2. With Trend Filter:")
    config2 = {
        'fast_window': 10,
        'slow_window': 30,
        'use_trend_filter': True,
        'trend_window': 100
    }
    strategy2 = SMACrossoverStrategy(config2)
    signals2 = strategy2.generate_signals(data)
    print_signal_summary("SMA Crossover with Trend Filter", signals2)


def demonstrate_rsi_mean_reversion():
    """Demonstrate RSI Mean Reversion Strategy."""
    print("\n" + "="*60)
    print("RSI Mean Reversion Strategy Demonstration")
    print("="*60)
    
    data = generate_sample_data(200)
    
    print("\n1. Conservative Settings:")
    config1 = {
        'rsi_period': 14,
        'oversold_threshold': 25,
        'overbought_threshold': 75,
        'use_smoothing': False
    }
    strategy1 = RSIMeanReversionStrategy(config1)
    signals1 = strategy1.generate_signals(data)
    print_signal_summary("Conservative RSI", signals1)
    
    print("\n2. Aggressive Settings with Smoothing:")
    config2 = {
        'rsi_period': 14,
        'oversold_threshold': 35,
        'overbought_threshold': 65,
        'use_smoothing': True,
        'smoothing_window': 3
    }
    strategy2 = RSIMeanReversionStrategy(config2)
    signals2 = strategy2.generate_signals(data)
    print_signal_summary("Aggressive RSI with Smoothing", signals2)


def demonstrate_bollinger_bands():
    """Demonstrate Bollinger Bands Strategy."""
    print("\n" + "="*60)
    print("Bollinger Bands Strategy Demonstration")
    print("="*60)
    
    data = generate_sample_data(200)
    
    print("\n1. Reversion Mode:")
    config1 = {
        'window': 20,
        'num_std_dev': 2.0,
        'mode': 'reversion',
        'exit_at_middle': False
    }
    strategy1 = BollingerBandsStrategy(config1)
    signals1 = strategy1.generate_signals(data)
    print_signal_summary("Bollinger Bands Reversion", signals1)
    
    print("\n2. Breakout Mode:")
    config2 = {
        'window': 20,
        'num_std_dev': 2.0,
        'mode': 'breakout',
        'exit_at_middle': True
    }
    strategy2 = BollingerBandsStrategy(config2)
    signals2 = strategy2.generate_signals(data)
    print_signal_summary("Bollinger Bands Breakout", signals2)


def demonstrate_composite_strategy():
    """Demonstrate Composite Strategy."""
    print("\n" + "="*60)
    print("Composite Strategy Demonstration")
    print("="*60)
    
    data = generate_sample_data(200)
    
    print("\n1. Balanced Weighting:")
    config1 = {
        'sma_weight': 0.33,
        'rsi_weight': 0.33,
        'bb_weight': 0.34,
        'signal_threshold': 0.5,
        'require_all': False
    }
    strategy1 = CompositeStrategy(config1)
    signals1 = strategy1.generate_signals(data)
    print_signal_summary("Balanced Composite", signals1)
    
    print("\n2. Trend-Focused (higher SMA weight):")
    config2 = {
        'sma_weight': 0.5,
        'rsi_weight': 0.25,
        'bb_weight': 0.25,
        'signal_threshold': 0.6,
        'require_all': False
    }
    strategy2 = CompositeStrategy(config2)
    signals2 = strategy2.generate_signals(data)
    print_signal_summary("Trend-Focused Composite", signals2)
    
    print("\n3. Require All Indicators:")
    config3 = {
        'sma_weight': 0.33,
        'rsi_weight': 0.33,
        'bb_weight': 0.34,
        'signal_threshold': 0.5,
        'require_all': True
    }
    strategy3 = CompositeStrategy(config3)
    signals3 = strategy3.generate_signals(data)
    print_signal_summary("All Indicators Required", signals3)


def main():
    """Run all demonstrations."""
    print("\n" + "="*60)
    print("Trading Strategies Demonstration")
    print("="*60)
    print("\nThis script demonstrates four trading strategies:")
    print("1. SMA Crossover Strategy")
    print("2. RSI Mean Reversion Strategy")
    print("3. Bollinger Bands Strategy")
    print("4. Composite Multi-Indicator Strategy")
    print("\nEach strategy can be configured with various parameters.")
    
    demonstrate_sma_crossover()
    demonstrate_rsi_mean_reversion()
    demonstrate_bollinger_bands()
    demonstrate_composite_strategy()
    
    print("\n" + "="*60)
    print("Demonstration Complete")
    print("="*60)
    print("\nAll strategies successfully generated signals.")
    print("Parameters can be easily adjusted via configuration dictionaries.")
    print("See README.md for detailed usage examples.\n")


if __name__ == '__main__':
    main()

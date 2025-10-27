import unittest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

from src.strategies import (
    SMACrossoverStrategy,
    RSIMeanReversionStrategy,
    BollingerBandsStrategy,
    CompositeStrategy,
    Signal,
)


def generate_sample_data(n_periods: int = 200, trend: str = 'up', seed: int = 42) -> pd.DataFrame:
    """
    Generate sample OHLCV data for testing.
    
    Args:
        n_periods: Number of periods to generate
        trend: Trend type - 'up', 'down', or 'sideways'
        seed: Random seed for reproducibility
        
    Returns:
        DataFrame with OHLCV data
    """
    np.random.seed(seed)
    
    dates = pd.date_range(end=datetime.now(), periods=n_periods, freq='D')
    
    if trend == 'up':
        base_prices = np.linspace(100, 150, n_periods)
    elif trend == 'down':
        base_prices = np.linspace(150, 100, n_periods)
    else:  # sideways
        base_prices = np.ones(n_periods) * 125
    
    noise = np.random.randn(n_periods) * 3
    close_prices = base_prices + noise
    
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


class TestSMACrossoverStrategy(unittest.TestCase):
    """Test cases for SMA Crossover Strategy."""
    
    def test_basic_crossover(self):
        """Test basic SMA crossover without trend filter."""
        data = generate_sample_data(200, 'sideways', seed=123)
        config = {
            'fast_window': 10,
            'slow_window': 30,
            'use_trend_filter': False
        }
        strategy = SMACrossoverStrategy(config)
        signals = strategy.generate_signals(data)
        
        self.assertEqual(len(signals), len(data))
        self.assertTrue(all(s in [Signal.BUY, Signal.SELL, Signal.HOLD] for s in signals))
    
    def test_with_trend_filter(self):
        """Test SMA crossover with trend filter."""
        data = generate_sample_data(200, 'up')
        config = {
            'fast_window': 10,
            'slow_window': 30,
            'use_trend_filter': True,
            'trend_window': 100
        }
        strategy = SMACrossoverStrategy(config)
        signals = strategy.generate_signals(data)
        
        self.assertEqual(len(signals), len(data))
    
    def test_invalid_config(self):
        """Test invalid configuration raises error."""
        config = {
            'fast_window': 30,
            'slow_window': 10
        }
        with self.assertRaises(ValueError):
            strategy = SMACrossoverStrategy(config)


class TestRSIMeanReversionStrategy(unittest.TestCase):
    """Test cases for RSI Mean Reversion Strategy."""
    
    def test_basic_rsi_strategy(self):
        """Test basic RSI mean reversion strategy."""
        data = generate_sample_data(200, 'sideways')
        config = {
            'rsi_period': 14,
            'oversold_threshold': 30,
            'overbought_threshold': 70,
            'use_smoothing': False
        }
        strategy = RSIMeanReversionStrategy(config)
        signals = strategy.generate_signals(data)
        
        self.assertEqual(len(signals), len(data))
        self.assertTrue(all(s in [Signal.BUY, Signal.SELL, Signal.HOLD] for s in signals))
    
    def test_with_smoothing(self):
        """Test RSI strategy with signal smoothing."""
        data = generate_sample_data(200, 'sideways')
        config = {
            'rsi_period': 14,
            'oversold_threshold': 25,
            'overbought_threshold': 75,
            'use_smoothing': True,
            'smoothing_window': 3
        }
        strategy = RSIMeanReversionStrategy(config)
        signals = strategy.generate_signals(data)
        
        self.assertEqual(len(signals), len(data))
    
    def test_invalid_thresholds(self):
        """Test invalid threshold configuration."""
        config = {
            'oversold_threshold': 70,
            'overbought_threshold': 30
        }
        with self.assertRaises(ValueError):
            strategy = RSIMeanReversionStrategy(config)


class TestBollingerBandsStrategy(unittest.TestCase):
    """Test cases for Bollinger Bands Strategy."""
    
    def test_reversion_mode(self):
        """Test Bollinger Bands in reversion mode."""
        data = generate_sample_data(200, 'sideways')
        config = {
            'window': 20,
            'num_std_dev': 2.0,
            'mode': 'reversion',
            'exit_at_middle': False
        }
        strategy = BollingerBandsStrategy(config)
        signals = strategy.generate_signals(data)
        
        self.assertEqual(len(signals), len(data))
        self.assertTrue(all(s in [Signal.BUY, Signal.SELL, Signal.HOLD] for s in signals))
    
    def test_breakout_mode(self):
        """Test Bollinger Bands in breakout mode."""
        data = generate_sample_data(200, 'up')
        config = {
            'window': 20,
            'num_std_dev': 2.0,
            'mode': 'breakout',
            'exit_at_middle': True
        }
        strategy = BollingerBandsStrategy(config)
        signals = strategy.generate_signals(data)
        
        self.assertEqual(len(signals), len(data))
    
    def test_invalid_mode(self):
        """Test invalid mode configuration."""
        config = {
            'mode': 'invalid_mode'
        }
        with self.assertRaises(ValueError):
            strategy = BollingerBandsStrategy(config)


class TestCompositeStrategy(unittest.TestCase):
    """Test cases for Composite Strategy."""
    
    def test_weighted_signals(self):
        """Test composite strategy with weighted signals."""
        data = generate_sample_data(200, 'up')
        config = {
            'sma_weight': 0.4,
            'rsi_weight': 0.3,
            'bb_weight': 0.3,
            'signal_threshold': 0.5,
            'require_all': False
        }
        strategy = CompositeStrategy(config)
        signals = strategy.generate_signals(data)
        
        self.assertEqual(len(signals), len(data))
        self.assertTrue(all(s in [Signal.BUY, Signal.SELL, Signal.HOLD] for s in signals))
    
    def test_require_all_mode(self):
        """Test composite strategy requiring all indicators."""
        data = generate_sample_data(200, 'up')
        config = {
            'sma_weight': 0.33,
            'rsi_weight': 0.33,
            'bb_weight': 0.34,
            'signal_threshold': 0.5,
            'require_all': True
        }
        strategy = CompositeStrategy(config)
        signals = strategy.generate_signals(data)
        
        self.assertEqual(len(signals), len(data))
    
    def test_invalid_weights(self):
        """Test invalid weight configuration."""
        config = {
            'sma_weight': 0.5,
            'rsi_weight': 0.3,
            'bb_weight': 0.3
        }
        with self.assertRaises(ValueError):
            strategy = CompositeStrategy(config)


if __name__ == '__main__':
    unittest.main()

import pandas as pd
import numpy as np
from typing import Dict, Any

from .base_strategy import Strategy, Signal
from ..indicators import calculate_sma


class SMACrossoverStrategy(Strategy):
    """
    Simple Moving Average (SMA) Crossover Strategy.
    
    Generates buy signals when fast SMA crosses above slow SMA,
    and sell signals when fast SMA crosses below slow SMA.
    
    Optional trend filter can be enabled to only take trades
    in the direction of a longer-term trend.
    
    Parameters:
        fast_window (int): Period for fast moving average (default: 10)
        slow_window (int): Period for slow moving average (default: 30)
        use_trend_filter (bool): Enable trend filter (default: False)
        trend_window (int): Period for trend moving average (default: 100)
    
    Example:
        >>> config = {
        ...     'fast_window': 10,
        ...     'slow_window': 30,
        ...     'use_trend_filter': True,
        ...     'trend_window': 100
        ... }
        >>> strategy = SMACrossoverStrategy(config)
        >>> signals = strategy.generate_signals(data)
    """
    
    def _validate_config(self):
        """Validate strategy configuration parameters."""
        fast_window = self.get_parameter('fast_window', 10)
        slow_window = self.get_parameter('slow_window', 30)
        trend_window = self.get_parameter('trend_window', 100)
        
        if fast_window >= slow_window:
            raise ValueError("fast_window must be less than slow_window")
        
        if self.get_parameter('use_trend_filter', False) and slow_window >= trend_window:
            raise ValueError("slow_window must be less than trend_window when using trend filter")
    
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals based on SMA crossover.
        
        Args:
            data: DataFrame with OHLCV data (must have 'close' column)
            
        Returns:
            Series of Signal enum values
        """
        close_prices = data['close']
        
        fast_window = self.get_parameter('fast_window', 10)
        slow_window = self.get_parameter('slow_window', 30)
        use_trend_filter = self.get_parameter('use_trend_filter', False)
        trend_window = self.get_parameter('trend_window', 100)
        
        fast_sma = calculate_sma(close_prices, fast_window)
        slow_sma = calculate_sma(close_prices, slow_window)
        
        signals = pd.Series(Signal.HOLD, index=data.index)
        
        crossover_up = (fast_sma > slow_sma) & (fast_sma.shift(1) <= slow_sma.shift(1))
        crossover_down = (fast_sma < slow_sma) & (fast_sma.shift(1) >= slow_sma.shift(1))
        
        if use_trend_filter:
            trend_sma = calculate_sma(close_prices, trend_window)
            uptrend = close_prices > trend_sma
            downtrend = close_prices < trend_sma
            
            signals.loc[crossover_up & uptrend] = Signal.BUY
            signals.loc[crossover_down & downtrend] = Signal.SELL
        else:
            signals.loc[crossover_up] = Signal.BUY
            signals.loc[crossover_down] = Signal.SELL
        
        return signals

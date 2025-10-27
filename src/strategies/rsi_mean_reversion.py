import pandas as pd
import numpy as np
from typing import Dict, Any

from .base_strategy import Strategy, Signal
from ..indicators import calculate_rsi, calculate_sma


class RSIMeanReversionStrategy(Strategy):
    """
    RSI Mean Reversion Strategy.
    
    Generates buy signals when RSI is oversold (below lower threshold)
    and sell signals when RSI is overbought (above upper threshold).
    
    Optional signal smoothing can be applied to reduce noise.
    
    Parameters:
        rsi_period (int): Period for RSI calculation (default: 14)
        oversold_threshold (float): RSI level considered oversold (default: 30)
        overbought_threshold (float): RSI level considered overbought (default: 70)
        use_smoothing (bool): Enable signal smoothing (default: False)
        smoothing_window (int): Period for smoothing RSI (default: 3)
        exit_at_midline (bool): Exit positions when RSI crosses 50 (default: False)
    
    Example:
        >>> config = {
        ...     'rsi_period': 14,
        ...     'oversold_threshold': 25,
        ...     'overbought_threshold': 75,
        ...     'use_smoothing': True,
        ...     'smoothing_window': 3
        ... }
        >>> strategy = RSIMeanReversionStrategy(config)
        >>> signals = strategy.generate_signals(data)
    """
    
    def _validate_config(self):
        """Validate strategy configuration parameters."""
        oversold = self.get_parameter('oversold_threshold', 30)
        overbought = self.get_parameter('overbought_threshold', 70)
        
        if oversold >= overbought:
            raise ValueError("oversold_threshold must be less than overbought_threshold")
        
        if oversold < 0 or oversold > 100:
            raise ValueError("oversold_threshold must be between 0 and 100")
        
        if overbought < 0 or overbought > 100:
            raise ValueError("overbought_threshold must be between 0 and 100")
    
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals based on RSI mean reversion.
        
        Args:
            data: DataFrame with OHLCV data (must have 'close' column)
            
        Returns:
            Series of Signal enum values
        """
        close_prices = data['close']
        
        rsi_period = self.get_parameter('rsi_period', 14)
        oversold_threshold = self.get_parameter('oversold_threshold', 30)
        overbought_threshold = self.get_parameter('overbought_threshold', 70)
        use_smoothing = self.get_parameter('use_smoothing', False)
        smoothing_window = self.get_parameter('smoothing_window', 3)
        exit_at_midline = self.get_parameter('exit_at_midline', False)
        
        rsi = calculate_rsi(close_prices, rsi_period)
        
        if use_smoothing:
            rsi = calculate_sma(rsi, smoothing_window)
        
        signals = pd.Series(Signal.HOLD, index=data.index)
        
        oversold = rsi < oversold_threshold
        oversold_prev = rsi.shift(1) >= oversold_threshold
        buy_condition = oversold & oversold_prev
        
        overbought = rsi > overbought_threshold
        overbought_prev = rsi.shift(1) <= overbought_threshold
        sell_condition = overbought & overbought_prev
        
        signals.loc[buy_condition] = Signal.BUY
        signals.loc[sell_condition] = Signal.SELL
        
        if exit_at_midline:
            crossing_up = (rsi > 50) & (rsi.shift(1) <= 50)
            crossing_down = (rsi < 50) & (rsi.shift(1) >= 50)
            signals.loc[crossing_up] = Signal.SELL
            signals.loc[crossing_down] = Signal.BUY
        
        return signals

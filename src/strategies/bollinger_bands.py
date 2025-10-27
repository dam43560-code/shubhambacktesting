import pandas as pd
import numpy as np
from typing import Dict, Any

from .base_strategy import Strategy, Signal
from ..indicators import calculate_bollinger_bands


class BollingerBandsStrategy(Strategy):
    """
    Bollinger Bands Breakout/Reversion Strategy.
    
    Can operate in two modes:
    - Breakout mode: Buy when price breaks above upper band, sell when breaks below lower band
    - Reversion mode: Buy when price touches lower band, sell when touches upper band
    
    Parameters:
        window (int): Period for moving average and standard deviation (default: 20)
        num_std_dev (float): Number of standard deviations for bands (default: 2.0)
        mode (str): Strategy mode - 'breakout' or 'reversion' (default: 'reversion')
        upper_multiplier (float): Multiplier for upper band deviation (default: 2.0)
        lower_multiplier (float): Multiplier for lower band deviation (default: 2.0)
        exit_at_middle (bool): Exit positions at middle band (default: False)
    
    Example:
        >>> config = {
        ...     'window': 20,
        ...     'num_std_dev': 2.0,
        ...     'mode': 'reversion',
        ...     'exit_at_middle': True
        ... }
        >>> strategy = BollingerBandsStrategy(config)
        >>> signals = strategy.generate_signals(data)
    """
    
    def _validate_config(self):
        """Validate strategy configuration parameters."""
        mode = self.get_parameter('mode', 'reversion')
        if mode not in ['breakout', 'reversion']:
            raise ValueError("mode must be either 'breakout' or 'reversion'")
        
        num_std_dev = self.get_parameter('num_std_dev', 2.0)
        if num_std_dev <= 0:
            raise ValueError("num_std_dev must be positive")
    
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals based on Bollinger Bands.
        
        Args:
            data: DataFrame with OHLCV data (must have 'close' column)
            
        Returns:
            Series of Signal enum values
        """
        close_prices = data['close']
        
        window = self.get_parameter('window', 20)
        num_std_dev = self.get_parameter('num_std_dev', 2.0)
        mode = self.get_parameter('mode', 'reversion')
        upper_multiplier = self.get_parameter('upper_multiplier', num_std_dev)
        lower_multiplier = self.get_parameter('lower_multiplier', num_std_dev)
        exit_at_middle = self.get_parameter('exit_at_middle', False)
        
        middle_band, _, _ = calculate_bollinger_bands(close_prices, window, num_std_dev)
        std = close_prices.rolling(window=window).std()
        upper_band = middle_band + (std * upper_multiplier)
        lower_band = middle_band - (std * lower_multiplier)
        
        signals = pd.Series(Signal.HOLD, index=data.index)
        
        if mode == 'reversion':
            touching_lower = (close_prices <= lower_band) & (close_prices.shift(1) > lower_band.shift(1))
            touching_upper = (close_prices >= upper_band) & (close_prices.shift(1) < upper_band.shift(1))
            
            signals.loc[touching_lower] = Signal.BUY
            signals.loc[touching_upper] = Signal.SELL
            
        else:  # breakout mode
            breaking_above = (close_prices > upper_band) & (close_prices.shift(1) <= upper_band.shift(1))
            breaking_below = (close_prices < lower_band) & (close_prices.shift(1) >= lower_band.shift(1))
            
            signals.loc[breaking_above] = Signal.BUY
            signals.loc[breaking_below] = Signal.SELL
        
        if exit_at_middle:
            crossing_middle_up = (close_prices > middle_band) & (close_prices.shift(1) <= middle_band.shift(1))
            crossing_middle_down = (close_prices < middle_band) & (close_prices.shift(1) >= middle_band.shift(1))
            
            if mode == 'reversion':
                signals.loc[crossing_middle_up] = Signal.SELL
                signals.loc[crossing_middle_down] = Signal.BUY
            else:
                signals.loc[crossing_middle_up] = Signal.HOLD
                signals.loc[crossing_middle_down] = Signal.HOLD
        
        return signals

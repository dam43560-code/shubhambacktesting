import pandas as pd
import numpy as np
from typing import Dict, Any, List

from .base_strategy import Strategy, Signal
from ..indicators import calculate_sma, calculate_rsi, calculate_bollinger_bands


class CompositeStrategy(Strategy):
    """
    Composite Multi-Indicator Strategy.
    
    Combines multiple indicators (SMA trend, RSI filter, Bollinger Bands confirmation)
    with configurable weighting and conditions. Signals are generated based on
    weighted scores from multiple indicators.
    
    Parameters:
        sma_fast_window (int): Fast SMA period (default: 10)
        sma_slow_window (int): Slow SMA period (default: 30)
        sma_weight (float): Weight for SMA indicator (default: 0.33)
        
        rsi_period (int): RSI period (default: 14)
        rsi_oversold (float): RSI oversold threshold (default: 30)
        rsi_overbought (float): RSI overbought threshold (default: 70)
        rsi_weight (float): Weight for RSI indicator (default: 0.33)
        
        bb_window (int): Bollinger Bands window (default: 20)
        bb_num_std (float): Bollinger Bands standard deviations (default: 2.0)
        bb_weight (float): Weight for Bollinger Bands indicator (default: 0.34)
        
        signal_threshold (float): Threshold for generating signals (default: 0.5)
        require_all (bool): Require all indicators to agree (default: False)
    
    Example:
        >>> config = {
        ...     'sma_weight': 0.4,
        ...     'rsi_weight': 0.3,
        ...     'bb_weight': 0.3,
        ...     'signal_threshold': 0.6,
        ...     'require_all': False
        ... }
        >>> strategy = CompositeStrategy(config)
        >>> signals = strategy.generate_signals(data)
    """
    
    def _validate_config(self):
        """Validate strategy configuration parameters."""
        sma_weight = self.get_parameter('sma_weight', 0.33)
        rsi_weight = self.get_parameter('rsi_weight', 0.33)
        bb_weight = self.get_parameter('bb_weight', 0.34)
        
        total_weight = sma_weight + rsi_weight + bb_weight
        if not np.isclose(total_weight, 1.0):
            raise ValueError(f"Weights must sum to 1.0, got {total_weight}")
        
        signal_threshold = self.get_parameter('signal_threshold', 0.5)
        if signal_threshold < 0 or signal_threshold > 1:
            raise ValueError("signal_threshold must be between 0 and 1")
    
    def _calculate_sma_signal(self, close_prices: pd.Series) -> pd.Series:
        """Calculate signal contribution from SMA crossover."""
        fast_window = self.get_parameter('sma_fast_window', 10)
        slow_window = self.get_parameter('sma_slow_window', 30)
        
        fast_sma = calculate_sma(close_prices, fast_window)
        slow_sma = calculate_sma(close_prices, slow_window)
        
        signal = pd.Series(0.0, index=close_prices.index)
        signal[fast_sma > slow_sma] = 1.0
        signal[fast_sma < slow_sma] = -1.0
        
        return signal
    
    def _calculate_rsi_signal(self, close_prices: pd.Series) -> pd.Series:
        """Calculate signal contribution from RSI."""
        rsi_period = self.get_parameter('rsi_period', 14)
        oversold = self.get_parameter('rsi_oversold', 30)
        overbought = self.get_parameter('rsi_overbought', 70)
        
        rsi = calculate_rsi(close_prices, rsi_period)
        
        signal = pd.Series(0.0, index=close_prices.index)
        signal[rsi < oversold] = 1.0
        signal[rsi > overbought] = -1.0
        signal[(rsi >= oversold) & (rsi <= overbought)] = 0.0
        
        return signal
    
    def _calculate_bb_signal(self, close_prices: pd.Series) -> pd.Series:
        """Calculate signal contribution from Bollinger Bands."""
        bb_window = self.get_parameter('bb_window', 20)
        bb_num_std = self.get_parameter('bb_num_std', 2.0)
        
        upper_band, middle_band, lower_band = calculate_bollinger_bands(
            close_prices, bb_window, bb_num_std
        )
        
        signal = pd.Series(0.0, index=close_prices.index)
        signal[close_prices <= lower_band] = 1.0
        signal[close_prices >= upper_band] = -1.0
        signal[(close_prices > lower_band) & (close_prices < upper_band)] = 0.0
        
        return signal
    
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals based on composite indicators.
        
        Args:
            data: DataFrame with OHLCV data (must have 'close' column)
            
        Returns:
            Series of Signal enum values
        """
        close_prices = data['close']
        
        sma_weight = self.get_parameter('sma_weight', 0.33)
        rsi_weight = self.get_parameter('rsi_weight', 0.33)
        bb_weight = self.get_parameter('bb_weight', 0.34)
        signal_threshold = self.get_parameter('signal_threshold', 0.5)
        require_all = self.get_parameter('require_all', False)
        
        sma_signal = self._calculate_sma_signal(close_prices)
        rsi_signal = self._calculate_rsi_signal(close_prices)
        bb_signal = self._calculate_bb_signal(close_prices)
        
        if require_all:
            composite_signal = pd.Series(0.0, index=close_prices.index)
            
            all_buy = (sma_signal > 0) & (rsi_signal > 0) & (bb_signal > 0)
            all_sell = (sma_signal < 0) & (rsi_signal < 0) & (bb_signal < 0)
            
            composite_signal[all_buy] = 1.0
            composite_signal[all_sell] = -1.0
        else:
            composite_signal = (
                sma_signal * sma_weight +
                rsi_signal * rsi_weight +
                bb_signal * bb_weight
            )
        
        signals = pd.Series(Signal.HOLD, index=data.index)
        signals[composite_signal >= signal_threshold] = Signal.BUY
        signals[composite_signal <= -signal_threshold] = Signal.SELL
        
        return signals

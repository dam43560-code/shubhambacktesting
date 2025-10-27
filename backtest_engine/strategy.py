"""
Trading strategy implementations
"""

import pandas as pd
import numpy as np
from abc import ABC, abstractmethod
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class Strategy(ABC):
    """Base class for all trading strategies"""
    
    def __init__(self, name: str, config: Dict[str, Any] = None):
        """
        Initialize strategy
        
        Args:
            name: Strategy name
            config: Configuration parameters
        """
        self.name = name
        self.config = config or {}
        
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on the strategy
        
        Args:
            data: Historical price data
            
        Returns:
            DataFrame with signals (1 for buy, -1 for sell, 0 for hold)
        """
        pass
    
    def __str__(self):
        return f"{self.__class__.__name__}(name={self.name})"


class MovingAverageCrossoverStrategy(Strategy):
    """
    Simple Moving Average Crossover Strategy
    Generates buy signal when short MA crosses above long MA
    Generates sell signal when short MA crosses below long MA
    """
    
    def __init__(
        self, 
        short_window: int = 20,
        long_window: int = 50,
        name: str = "MA_Crossover"
    ):
        """
        Initialize MA Crossover strategy
        
        Args:
            short_window: Short moving average period
            long_window: Long moving average period
            name: Strategy name
        """
        config = {
            "short_window": short_window,
            "long_window": long_window
        }
        super().__init__(name, config)
        self.short_window = short_window
        self.long_window = long_window
        
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate signals based on MA crossover"""
        logger.info(f"Generating signals for {self.name}")
        
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0.0
        
        # Calculate moving averages
        signals['short_ma'] = data['Close'].rolling(
            window=self.short_window, 
            min_periods=1
        ).mean()
        signals['long_ma'] = data['Close'].rolling(
            window=self.long_window,
            min_periods=1
        ).mean()
        
        # Generate signals
        mask = signals.index[self.short_window:]
        signals.loc[mask, 'signal'] = np.where(
            signals.loc[mask, 'short_ma'] > signals.loc[mask, 'long_ma'],
            1.0,
            0.0
        )
        
        # Generate trading orders (difference in signal)
        signals['positions'] = signals['signal'].diff()
        
        return signals


class MeanReversionStrategy(Strategy):
    """
    Mean Reversion Strategy using Bollinger Bands
    Generates buy signal when price is below lower band
    Generates sell signal when price is above upper band
    """
    
    def __init__(
        self,
        window: int = 20,
        num_std: float = 2.0,
        name: str = "Mean_Reversion"
    ):
        """
        Initialize Mean Reversion strategy
        
        Args:
            window: Rolling window for moving average
            num_std: Number of standard deviations for bands
            name: Strategy name
        """
        config = {
            "window": window,
            "num_std": num_std
        }
        super().__init__(name, config)
        self.window = window
        self.num_std = num_std
        
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate signals based on Bollinger Bands"""
        logger.info(f"Generating signals for {self.name}")
        
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0.0
        
        # Calculate Bollinger Bands
        signals['ma'] = data['Close'].rolling(
            window=self.window,
            min_periods=1
        ).mean()
        signals['std'] = data['Close'].rolling(
            window=self.window,
            min_periods=1
        ).std()
        
        signals['upper_band'] = signals['ma'] + (signals['std'] * self.num_std)
        signals['lower_band'] = signals['ma'] - (signals['std'] * self.num_std)
        
        # Generate signals
        # Buy when price crosses below lower band
        # Sell when price crosses above upper band
        signals['signal'] = 0.0
        signals.loc[data['Close'] < signals['lower_band'], 'signal'] = 1.0
        signals.loc[data['Close'] > signals['upper_band'], 'signal'] = -1.0
        
        # Generate trading orders
        signals['positions'] = signals['signal'].diff()
        
        return signals


class RSIStrategy(Strategy):
    """
    Relative Strength Index (RSI) Strategy
    Generates buy signal when RSI is oversold (< 30)
    Generates sell signal when RSI is overbought (> 70)
    """
    
    def __init__(
        self,
        period: int = 14,
        oversold: int = 30,
        overbought: int = 70,
        name: str = "RSI_Strategy"
    ):
        """
        Initialize RSI strategy
        
        Args:
            period: RSI calculation period
            oversold: Oversold threshold
            overbought: Overbought threshold
            name: Strategy name
        """
        config = {
            "period": period,
            "oversold": oversold,
            "overbought": overbought
        }
        super().__init__(name, config)
        self.period = period
        self.oversold = oversold
        self.overbought = overbought
        
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """Generate signals based on RSI"""
        logger.info(f"Generating signals for {self.name}")
        
        signals = pd.DataFrame(index=data.index)
        signals['signal'] = 0.0
        
        # Calculate RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.period).mean()
        
        rs = gain / loss
        signals['rsi'] = 100 - (100 / (1 + rs))
        
        # Generate signals
        signals.loc[signals['rsi'] < self.oversold, 'signal'] = 1.0
        signals.loc[signals['rsi'] > self.overbought, 'signal'] = -1.0
        
        # Generate trading orders
        signals['positions'] = signals['signal'].diff()
        
        return signals

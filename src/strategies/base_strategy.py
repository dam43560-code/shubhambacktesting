from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, Any
import pandas as pd


class Signal(Enum):
    """Trading signal enum."""
    BUY = 1
    SELL = -1
    HOLD = 0


class Strategy(ABC):
    """
    Base class for trading strategies.
    
    All concrete strategies should inherit from this class and implement
    the generate_signals method.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize strategy with configuration parameters.
        
        Args:
            config: Dictionary of configuration parameters
        """
        self.config = config or {}
        self._validate_config()
    
    def _validate_config(self):
        """
        Validate configuration parameters.
        Override in subclasses to add custom validation.
        """
        pass
    
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals based on the strategy logic.
        
        Args:
            data: DataFrame with OHLCV data (columns: open, high, low, close, volume)
            
        Returns:
            Series of Signal enum values (BUY, SELL, HOLD)
        """
        pass
    
    def get_parameter(self, key: str, default: Any = None) -> Any:
        """
        Get parameter from configuration.
        
        Args:
            key: Parameter name
            default: Default value if parameter not found
            
        Returns:
            Parameter value or default
        """
        return self.config.get(key, default)

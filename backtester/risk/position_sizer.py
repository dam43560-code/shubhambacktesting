from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)


class PositionSizingMethod(Enum):
    FIXED = "fixed"
    PERCENT_EQUITY = "percent_equity"
    KELLY = "kelly"


class PositionSizer(ABC):
    @abstractmethod
    def calculate_position_size(
        self,
        symbol: str,
        signal_strength: float,
        current_price: float,
        available_capital: float,
        portfolio_equity: float,
        metadata: Optional[Dict] = None
    ) -> float:
        pass


class FixedPositionSizer(PositionSizer):
    def __init__(self, fixed_quantity: float):
        self.fixed_quantity = fixed_quantity
    
    def calculate_position_size(
        self,
        symbol: str,
        signal_strength: float,
        current_price: float,
        available_capital: float,
        portfolio_equity: float,
        metadata: Optional[Dict] = None
    ) -> float:
        return self.fixed_quantity * signal_strength


class PercentEquityPositionSizer(PositionSizer):
    def __init__(self, percent: float):
        if not 0 < percent <= 100:
            raise ValueError("Percent must be between 0 and 100")
        self.percent = percent
    
    def calculate_position_size(
        self,
        symbol: str,
        signal_strength: float,
        current_price: float,
        available_capital: float,
        portfolio_equity: float,
        metadata: Optional[Dict] = None
    ) -> float:
        if current_price <= 0:
            return 0.0
        
        capital_to_allocate = portfolio_equity * (self.percent / 100.0) * signal_strength
        max_shares = capital_to_allocate / current_price
        
        affordable_shares = available_capital / current_price if current_price > 0 else 0
        
        return min(max_shares, affordable_shares)


class KellyPositionSizer(PositionSizer):
    def __init__(
        self,
        win_rate: Optional[float] = None,
        win_loss_ratio: Optional[float] = None,
        max_kelly_fraction: float = 0.25,
        default_fraction: float = 0.02
    ):
        self.win_rate = win_rate
        self.win_loss_ratio = win_loss_ratio
        self.max_kelly_fraction = max_kelly_fraction
        self.default_fraction = default_fraction
    
    def calculate_kelly_fraction(
        self,
        win_rate: Optional[float] = None,
        win_loss_ratio: Optional[float] = None
    ) -> float:
        wr = win_rate if win_rate is not None else self.win_rate
        wl = win_loss_ratio if win_loss_ratio is not None else self.win_loss_ratio
        
        if wr is None or wl is None:
            logger.debug(f"Using default Kelly fraction: {self.default_fraction}")
            return self.default_fraction
        
        if not (0 < wr < 1):
            logger.warning(f"Invalid win rate {wr}, using default")
            return self.default_fraction
        
        if wl <= 0:
            logger.warning(f"Invalid win/loss ratio {wl}, using default")
            return self.default_fraction
        
        kelly = wr - ((1 - wr) / wl)
        kelly = max(0, min(kelly, self.max_kelly_fraction))
        
        logger.debug(f"Kelly fraction: {kelly:.4f} (win_rate={wr:.2f}, win_loss_ratio={wl:.2f})")
        return kelly
    
    def calculate_position_size(
        self,
        symbol: str,
        signal_strength: float,
        current_price: float,
        available_capital: float,
        portfolio_equity: float,
        metadata: Optional[Dict] = None
    ) -> float:
        if current_price <= 0:
            return 0.0
        
        win_rate = None
        win_loss_ratio = None
        
        if metadata:
            win_rate = metadata.get('win_rate')
            win_loss_ratio = metadata.get('win_loss_ratio')
        
        kelly_fraction = self.calculate_kelly_fraction(win_rate, win_loss_ratio)
        
        capital_to_allocate = portfolio_equity * kelly_fraction * signal_strength
        
        max_shares = capital_to_allocate / current_price
        affordable_shares = available_capital / current_price if current_price > 0 else 0
        
        return min(max_shares, affordable_shares)


def create_position_sizer(
    method: PositionSizingMethod,
    **kwargs
) -> PositionSizer:
    if method == PositionSizingMethod.FIXED:
        fixed_quantity = kwargs.get('fixed_quantity', 100)
        return FixedPositionSizer(fixed_quantity)
    
    elif method == PositionSizingMethod.PERCENT_EQUITY:
        percent = kwargs.get('percent_equity', 10.0)
        return PercentEquityPositionSizer(percent)
    
    elif method == PositionSizingMethod.KELLY:
        return KellyPositionSizer(
            win_rate=kwargs.get('win_rate'),
            win_loss_ratio=kwargs.get('win_loss_ratio'),
            max_kelly_fraction=kwargs.get('max_kelly_fraction', 0.25),
            default_fraction=kwargs.get('default_fraction', 0.02)
        )
    
    else:
        raise ValueError(f"Unknown position sizing method: {method}")

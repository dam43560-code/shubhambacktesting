from dataclasses import dataclass, field
from typing import Optional, Dict
from .position_sizer import PositionSizingMethod
from .stop_loss import StopLossConfig, TakeProfitConfig


@dataclass
class RiskConfig:
    enabled: bool = True
    
    position_sizing_method: PositionSizingMethod = PositionSizingMethod.PERCENT_EQUITY
    fixed_quantity: float = 100.0
    percent_equity: float = 10.0
    
    kelly_win_rate: Optional[float] = None
    kelly_win_loss_ratio: Optional[float] = None
    kelly_max_fraction: float = 0.25
    kelly_default_fraction: float = 0.02
    
    max_position_size: Optional[float] = None
    min_position_size: float = 1.0
    
    max_capital_per_trade: Optional[float] = None
    max_capital_per_trade_pct: Optional[float] = None
    
    max_concurrent_positions: Optional[int] = None
    
    max_drawdown_pct: Optional[float] = None
    
    stop_loss_config: StopLossConfig = field(default_factory=StopLossConfig)
    take_profit_config: TakeProfitConfig = field(default_factory=TakeProfitConfig)
    
    def __post_init__(self):
        if self.position_sizing_method == PositionSizingMethod.PERCENT_EQUITY:
            if not 0 < self.percent_equity <= 100:
                raise ValueError("percent_equity must be between 0 and 100")
        
        if self.max_drawdown_pct is not None:
            if not 0 < self.max_drawdown_pct <= 100:
                raise ValueError("max_drawdown_pct must be between 0 and 100")
        
        if self.max_capital_per_trade_pct is not None:
            if not 0 < self.max_capital_per_trade_pct <= 100:
                raise ValueError("max_capital_per_trade_pct must be between 0 and 100")
    
    def get_position_sizer_kwargs(self) -> Dict:
        if self.position_sizing_method == PositionSizingMethod.FIXED:
            return {'fixed_quantity': self.fixed_quantity}
        
        elif self.position_sizing_method == PositionSizingMethod.PERCENT_EQUITY:
            return {'percent_equity': self.percent_equity}
        
        elif self.position_sizing_method == PositionSizingMethod.KELLY:
            return {
                'win_rate': self.kelly_win_rate,
                'win_loss_ratio': self.kelly_win_loss_ratio,
                'max_kelly_fraction': self.kelly_max_fraction,
                'default_fraction': self.kelly_default_fraction
            }
        
        return {}


@dataclass
class StrategyRiskConfig:
    strategy_id: str
    risk_config: Optional[RiskConfig] = None
    
    def __post_init__(self):
        if self.risk_config is None:
            self.risk_config = RiskConfig()

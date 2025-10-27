from dataclasses import dataclass, field
from typing import Dict, Optional, Literal

from .cost_model import CostModel, SlippageModel


@dataclass
class EngineConfig:
    initial_capital: float = 100000.0
    portfolio_mode: Literal["shared", "isolated"] = "shared"
    strategy_allocations: Optional[Dict[str, float]] = None
    
    per_trade_fee: float = 0.0
    commission_pct: float = 0.001
    min_commission: float = 1.0
    
    slippage_model: Literal["fixed", "volatility"] = "fixed"
    fixed_slippage_pct: float = 0.0001
    volatility_multiplier: float = 0.5
    
    latency_ms: int = 0
    partial_fill_prob: float = 0.0
    partial_fill_min_pct: float = 0.5
    
    record_equity_frequency: int = 1
    
    def __post_init__(self):
        if self.strategy_allocations is None:
            self.strategy_allocations = {}
    
    def get_cost_model(self) -> CostModel:
        return CostModel(
            per_trade_fee=self.per_trade_fee,
            commission_pct=self.commission_pct,
            min_commission=self.min_commission
        )
    
    def get_slippage_model(self) -> SlippageModel:
        return SlippageModel(
            model_type=self.slippage_model,
            fixed_slippage_pct=self.fixed_slippage_pct,
            volatility_multiplier=self.volatility_multiplier
        )

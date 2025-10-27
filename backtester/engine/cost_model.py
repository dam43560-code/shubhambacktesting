from dataclasses import dataclass
from typing import Literal


@dataclass
class CostModel:
    per_trade_fee: float = 0.0
    commission_pct: float = 0.0
    min_commission: float = 0.0
    
    def calculate_commission(self, quantity: float, price: float) -> float:
        notional_value = abs(quantity * price)
        commission = self.per_trade_fee + (notional_value * self.commission_pct)
        return max(commission, self.min_commission)


@dataclass  
class SlippageModel:
    model_type: Literal["fixed", "volatility"] = "fixed"
    fixed_slippage_pct: float = 0.0
    volatility_multiplier: float = 0.0
    
    def calculate_slippage(self, side: str, price: float, volatility: float = 0.0) -> float:
        if self.model_type == "fixed":
            slippage_amount = price * self.fixed_slippage_pct
        else:
            slippage_amount = price * volatility * self.volatility_multiplier
        
        if side.lower() == "buy":
            return slippage_amount
        else:
            return -slippage_amount
    
    def apply_slippage(self, side: str, price: float, volatility: float = 0.0) -> float:
        slippage = self.calculate_slippage(side, price, volatility)
        return price + slippage

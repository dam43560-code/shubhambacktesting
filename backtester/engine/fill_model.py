from dataclasses import dataclass
from typing import Optional, List
import random
from datetime import datetime, timedelta

from .order import Order, OrderType, OrderSide
from .events import FillEvent, MarketDataEvent
from .cost_model import CostModel, SlippageModel


@dataclass
class FillModel:
    cost_model: CostModel
    slippage_model: SlippageModel
    latency_ms: int = 0
    partial_fill_prob: float = 0.0
    partial_fill_min_pct: float = 0.5
    
    def simulate_fill(
        self, 
        order: Order, 
        market_data: MarketDataEvent,
        current_volatility: float = 0.0
    ) -> Optional[List[FillEvent]]:
        if order.order_type == OrderType.LIMIT:
            if not self._can_fill_limit_order(order, market_data):
                return None
        
        fills = []
        remaining = order.remaining_quantity
        fill_timestamp = order.timestamp
        
        if self.latency_ms > 0:
            fill_timestamp = order.timestamp + timedelta(milliseconds=self.latency_ms)
        
        if self.partial_fill_prob > 0 and random.random() < self.partial_fill_prob:
            fill_pct = random.uniform(self.partial_fill_min_pct, 1.0)
            fill_quantity = remaining * fill_pct
        else:
            fill_quantity = remaining
        
        base_price = self._get_fill_price(order, market_data)
        fill_price = self.slippage_model.apply_slippage(
            order.side.value, 
            base_price, 
            current_volatility
        )
        
        slippage = abs(fill_price - base_price)
        commission = self.cost_model.calculate_commission(fill_quantity, fill_price)
        
        fill_event = FillEvent(
            timestamp=fill_timestamp,
            order_id=order.order_id,
            strategy_id=order.strategy_id,
            symbol=order.symbol,
            side=order.side.value,
            quantity=fill_quantity,
            fill_price=fill_price,
            commission=commission,
            slippage=slippage
        )
        
        fills.append(fill_event)
        order.update_fill(fill_quantity, fill_price)
        
        return fills
    
    def _can_fill_limit_order(self, order: Order, market_data: MarketDataEvent) -> bool:
        if order.side == OrderSide.BUY:
            return market_data.low <= order.limit_price
        else:
            return market_data.high >= order.limit_price
    
    def _get_fill_price(self, order: Order, market_data: MarketDataEvent) -> float:
        if order.order_type == OrderType.LIMIT:
            return order.limit_price
        else:
            return market_data.close

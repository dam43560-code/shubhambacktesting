from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional
import uuid


class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"


class OrderSide(Enum):
    BUY = "buy"
    SELL = "sell"


class OrderStatus(Enum):
    PENDING = "pending"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


@dataclass
class Order:
    strategy_id: str
    symbol: str
    order_type: OrderType
    side: OrderSide
    quantity: float
    timestamp: datetime
    order_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    limit_price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING
    filled_quantity: float = 0.0
    average_fill_price: float = 0.0
    
    def __post_init__(self):
        if self.order_type == OrderType.LIMIT and self.limit_price is None:
            raise ValueError("Limit orders require a limit_price")
        if self.quantity <= 0:
            raise ValueError("Order quantity must be positive")
    
    @property
    def remaining_quantity(self) -> float:
        return self.quantity - self.filled_quantity
    
    @property
    def is_complete(self) -> bool:
        return self.filled_quantity >= self.quantity
    
    def update_fill(self, fill_quantity: float, fill_price: float):
        if fill_quantity <= 0:
            raise ValueError("Fill quantity must be positive")
        if self.filled_quantity + fill_quantity > self.quantity:
            raise ValueError("Fill quantity exceeds order quantity")
        
        total_cost_before = self.average_fill_price * self.filled_quantity
        total_cost_after = total_cost_before + (fill_price * fill_quantity)
        self.filled_quantity += fill_quantity
        self.average_fill_price = total_cost_after / self.filled_quantity
        
        if self.is_complete:
            self.status = OrderStatus.FILLED
        else:
            self.status = OrderStatus.PARTIALLY_FILLED

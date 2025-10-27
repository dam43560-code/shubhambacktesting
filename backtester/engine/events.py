from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Dict, Any
from enum import Enum


class EventType(Enum):
    MARKET_DATA = "market_data"
    SIGNAL = "signal"
    ORDER = "order"
    FILL = "fill"


@dataclass
class Event:
    event_type: EventType
    timestamp: datetime


@dataclass
class MarketDataEvent(Event):
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    
    def __init__(self, timestamp: datetime, symbol: str, open: float, high: float, 
                 low: float, close: float, volume: float):
        super().__init__(EventType.MARKET_DATA, timestamp)
        self.symbol = symbol
        self.open = open
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume


@dataclass
class SignalEvent(Event):
    strategy_id: str
    symbol: str
    signal_type: str
    strength: float
    metadata: Optional[Dict[str, Any]] = None
    
    def __init__(self, timestamp: datetime, strategy_id: str, symbol: str, 
                 signal_type: str, strength: float = 1.0, metadata: Optional[Dict[str, Any]] = None):
        super().__init__(EventType.SIGNAL, timestamp)
        self.strategy_id = strategy_id
        self.symbol = symbol
        self.signal_type = signal_type
        self.strength = strength
        self.metadata = metadata or {}


@dataclass
class OrderEvent(Event):
    order_id: str
    strategy_id: str
    symbol: str
    order_type: str
    side: str
    quantity: float
    limit_price: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def __init__(self, timestamp: datetime, order_id: str, strategy_id: str, 
                 symbol: str, order_type: str, side: str, quantity: float,
                 limit_price: Optional[float] = None, metadata: Optional[Dict[str, Any]] = None):
        super().__init__(EventType.ORDER, timestamp)
        self.order_id = order_id
        self.strategy_id = strategy_id
        self.symbol = symbol
        self.order_type = order_type
        self.side = side
        self.quantity = quantity
        self.limit_price = limit_price
        self.metadata = metadata or {}


@dataclass
class FillEvent(Event):
    order_id: str
    strategy_id: str
    symbol: str
    side: str
    quantity: float
    fill_price: float
    commission: float
    slippage: float
    metadata: Optional[Dict[str, Any]] = None
    
    def __init__(self, timestamp: datetime, order_id: str, strategy_id: str,
                 symbol: str, side: str, quantity: float, fill_price: float,
                 commission: float, slippage: float, metadata: Optional[Dict[str, Any]] = None):
        super().__init__(EventType.FILL, timestamp)
        self.order_id = order_id
        self.strategy_id = strategy_id
        self.symbol = symbol
        self.side = side
        self.quantity = quantity
        self.fill_price = fill_price
        self.commission = commission
        self.slippage = slippage
        self.metadata = metadata or {}

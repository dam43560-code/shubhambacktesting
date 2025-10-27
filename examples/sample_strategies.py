from typing import Optional, List, Union
from collections import deque
import uuid

from backtester.strategy import BaseStrategy
from backtester.engine.events import MarketDataEvent, SignalEvent, OrderEvent, FillEvent


class SimpleMovingAverageCrossover(BaseStrategy):
    def __init__(self, strategy_id: str, short_window: int = 10, long_window: int = 30, 
                 position_size: float = 100):
        super().__init__(strategy_id)
        self.short_window = short_window
        self.long_window = long_window
        self.position_size = position_size
        self.prices = deque(maxlen=long_window)
        self.position = 0
    
    def on_market_data(self, event: MarketDataEvent) -> Optional[Union[SignalEvent, List[SignalEvent]]]:
        self.prices.append(event.close)
        
        if len(self.prices) < self.long_window:
            return None
        
        short_ma = sum(list(self.prices)[-self.short_window:]) / self.short_window
        long_ma = sum(self.prices) / self.long_window
        
        if short_ma > long_ma and self.position <= 0:
            return SignalEvent(
                timestamp=event.timestamp,
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                signal_type="BUY",
                strength=1.0
            )
        elif short_ma < long_ma and self.position >= 0:
            return SignalEvent(
                timestamp=event.timestamp,
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                signal_type="SELL",
                strength=1.0
            )
        
        return None
    
    def on_signal(self, event: SignalEvent) -> Optional[Union[OrderEvent, List[OrderEvent]]]:
        if event.signal_type == "BUY":
            return OrderEvent(
                timestamp=event.timestamp,
                order_id=str(uuid.uuid4()),
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                order_type="market",
                side="buy",
                quantity=self.position_size
            )
        elif event.signal_type == "SELL":
            return OrderEvent(
                timestamp=event.timestamp,
                order_id=str(uuid.uuid4()),
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                order_type="market",
                side="sell",
                quantity=self.position_size
            )
        
        return None
    
    def on_fill(self, event: FillEvent):
        if event.side.lower() == "buy":
            self.position += event.quantity
        else:
            self.position -= event.quantity


class MomentumStrategy(BaseStrategy):
    def __init__(self, strategy_id: str, lookback_period: int = 20, 
                 momentum_threshold: float = 0.02, position_size: float = 50):
        super().__init__(strategy_id)
        self.lookback_period = lookback_period
        self.momentum_threshold = momentum_threshold
        self.position_size = position_size
        self.prices = deque(maxlen=lookback_period)
        self.position = 0
    
    def on_market_data(self, event: MarketDataEvent) -> Optional[Union[SignalEvent, List[SignalEvent]]]:
        self.prices.append(event.close)
        
        if len(self.prices) < self.lookback_period:
            return None
        
        momentum = (self.prices[-1] - self.prices[0]) / self.prices[0]
        
        if momentum > self.momentum_threshold and self.position <= 0:
            return SignalEvent(
                timestamp=event.timestamp,
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                signal_type="BUY",
                strength=abs(momentum)
            )
        elif momentum < -self.momentum_threshold and self.position >= 0:
            return SignalEvent(
                timestamp=event.timestamp,
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                signal_type="SELL",
                strength=abs(momentum)
            )
        
        return None
    
    def on_signal(self, event: SignalEvent) -> Optional[Union[OrderEvent, List[OrderEvent]]]:
        if event.signal_type == "BUY":
            return OrderEvent(
                timestamp=event.timestamp,
                order_id=str(uuid.uuid4()),
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                order_type="market",
                side="buy",
                quantity=self.position_size
            )
        elif event.signal_type == "SELL":
            return OrderEvent(
                timestamp=event.timestamp,
                order_id=str(uuid.uuid4()),
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                order_type="market",
                side="sell",
                quantity=self.position_size
            )
        
        return None
    
    def on_fill(self, event: FillEvent):
        if event.side.lower() == "buy":
            self.position += event.quantity
        else:
            self.position -= event.quantity


class BuyAndHoldStrategy(BaseStrategy):
    def __init__(self, strategy_id: str, position_size: float = 100):
        super().__init__(strategy_id)
        self.position_size = position_size
        self.position = 0
        self.bought = False
    
    def on_market_data(self, event: MarketDataEvent) -> Optional[Union[SignalEvent, List[SignalEvent]]]:
        if not self.bought:
            self.bought = True
            return SignalEvent(
                timestamp=event.timestamp,
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                signal_type="BUY",
                strength=1.0
            )
        return None
    
    def on_signal(self, event: SignalEvent) -> Optional[Union[OrderEvent, List[OrderEvent]]]:
        if event.signal_type == "BUY" and self.position == 0:
            return OrderEvent(
                timestamp=event.timestamp,
                order_id=str(uuid.uuid4()),
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                order_type="market",
                side="buy",
                quantity=self.position_size
            )
        return None
    
    def on_fill(self, event: FillEvent):
        if event.side.lower() == "buy":
            self.position += event.quantity

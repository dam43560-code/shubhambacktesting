from abc import ABC, abstractmethod
from typing import Optional, List, Union
from datetime import datetime

from backtester.engine.events import MarketDataEvent, SignalEvent, OrderEvent, FillEvent


class BaseStrategy(ABC):
    def __init__(self, strategy_id: str):
        self.strategy_id = strategy_id
    
    @abstractmethod
    def on_market_data(self, event: MarketDataEvent) -> Optional[Union[SignalEvent, List[SignalEvent]]]:
        pass
    
    def on_signal(self, event: SignalEvent) -> Optional[Union[OrderEvent, List[OrderEvent]]]:
        return None
    
    def on_fill(self, event: FillEvent):
        pass

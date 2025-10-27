from dataclasses import dataclass, field
from typing import Dict, Optional, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class StopLossConfig:
    enabled: bool = False
    stop_loss_pct: Optional[float] = None
    trailing_stop_pct: Optional[float] = None
    
    def __post_init__(self):
        if self.enabled and self.stop_loss_pct is None and self.trailing_stop_pct is None:
            raise ValueError("Must specify either stop_loss_pct or trailing_stop_pct when enabled")


@dataclass
class TakeProfitConfig:
    enabled: bool = False
    take_profit_pct: Optional[float] = None
    
    def __post_init__(self):
        if self.enabled and self.take_profit_pct is None:
            raise ValueError("Must specify take_profit_pct when enabled")


@dataclass
class PositionStopLoss:
    symbol: str
    strategy_id: str
    entry_price: float
    quantity: float
    side: str
    stop_loss_price: Optional[float] = None
    take_profit_price: Optional[float] = None
    trailing_stop_price: Optional[float] = None
    highest_price: Optional[float] = None
    lowest_price: Optional[float] = None
    created_at: datetime = field(default_factory=datetime.now)
    
    def update_trailing_stop(self, current_price: float, trailing_stop_pct: float) -> bool:
        if self.side.lower() == "buy":
            if self.highest_price is None or current_price > self.highest_price:
                self.highest_price = current_price
                new_stop = current_price * (1 - trailing_stop_pct / 100.0)
                
                if self.trailing_stop_price is None or new_stop > self.trailing_stop_price:
                    old_stop = self.trailing_stop_price
                    self.trailing_stop_price = new_stop
                    logger.debug(
                        f"Updated trailing stop for {self.symbol}: "
                        f"{old_stop:.2f} -> {new_stop:.2f} (price: {current_price:.2f})"
                    )
                    return True
        else:
            if self.lowest_price is None or current_price < self.lowest_price:
                self.lowest_price = current_price
                new_stop = current_price * (1 + trailing_stop_pct / 100.0)
                
                if self.trailing_stop_price is None or new_stop < self.trailing_stop_price:
                    old_stop = self.trailing_stop_price
                    self.trailing_stop_price = new_stop
                    logger.debug(
                        f"Updated trailing stop for {self.symbol}: "
                        f"{old_stop:.2f} -> {new_stop:.2f} (price: {current_price:.2f})"
                    )
                    return True
        
        return False
    
    def should_stop_loss(self, current_price: float) -> bool:
        if self.side.lower() == "buy":
            if self.stop_loss_price and current_price <= self.stop_loss_price:
                logger.info(
                    f"Stop loss triggered for {self.symbol}: "
                    f"price {current_price:.2f} <= stop {self.stop_loss_price:.2f}"
                )
                return True
            
            if self.trailing_stop_price and current_price <= self.trailing_stop_price:
                logger.info(
                    f"Trailing stop triggered for {self.symbol}: "
                    f"price {current_price:.2f} <= trailing stop {self.trailing_stop_price:.2f}"
                )
                return True
        else:
            if self.stop_loss_price and current_price >= self.stop_loss_price:
                logger.info(
                    f"Stop loss triggered for {self.symbol}: "
                    f"price {current_price:.2f} >= stop {self.stop_loss_price:.2f}"
                )
                return True
            
            if self.trailing_stop_price and current_price >= self.trailing_stop_price:
                logger.info(
                    f"Trailing stop triggered for {self.symbol}: "
                    f"price {current_price:.2f} >= trailing stop {self.trailing_stop_price:.2f}"
                )
                return True
        
        return False
    
    def should_take_profit(self, current_price: float) -> bool:
        if not self.take_profit_price:
            return False
        
        if self.side.lower() == "buy":
            if current_price >= self.take_profit_price:
                logger.info(
                    f"Take profit triggered for {self.symbol}: "
                    f"price {current_price:.2f} >= target {self.take_profit_price:.2f}"
                )
                return True
        else:
            if current_price <= self.take_profit_price:
                logger.info(
                    f"Take profit triggered for {self.symbol}: "
                    f"price {current_price:.2f} <= target {self.take_profit_price:.2f}"
                )
                return True
        
        return False


class StopLossManager:
    def __init__(
        self,
        stop_loss_config: Optional[StopLossConfig] = None,
        take_profit_config: Optional[TakeProfitConfig] = None
    ):
        self.stop_loss_config = stop_loss_config or StopLossConfig()
        self.take_profit_config = take_profit_config or TakeProfitConfig()
        self.position_stops: Dict[str, PositionStopLoss] = {}
    
    def add_position(
        self,
        symbol: str,
        strategy_id: str,
        entry_price: float,
        quantity: float,
        side: str,
        custom_stop_loss_pct: Optional[float] = None,
        custom_take_profit_pct: Optional[float] = None
    ) -> PositionStopLoss:
        key = f"{strategy_id}:{symbol}"
        
        stop_loss_price = None
        if self.stop_loss_config.enabled or custom_stop_loss_pct is not None:
            stop_pct = custom_stop_loss_pct if custom_stop_loss_pct is not None else self.stop_loss_config.stop_loss_pct
            if stop_pct:
                if side.lower() == "buy":
                    stop_loss_price = entry_price * (1 - stop_pct / 100.0)
                else:
                    stop_loss_price = entry_price * (1 + stop_pct / 100.0)
        
        take_profit_price = None
        if self.take_profit_config.enabled or custom_take_profit_pct is not None:
            tp_pct = custom_take_profit_pct if custom_take_profit_pct is not None else self.take_profit_config.take_profit_pct
            if tp_pct:
                if side.lower() == "buy":
                    take_profit_price = entry_price * (1 + tp_pct / 100.0)
                else:
                    take_profit_price = entry_price * (1 - tp_pct / 100.0)
        
        trailing_stop_price = None
        if self.stop_loss_config.trailing_stop_pct:
            if side.lower() == "buy":
                trailing_stop_price = entry_price * (1 - self.stop_loss_config.trailing_stop_pct / 100.0)
            else:
                trailing_stop_price = entry_price * (1 + self.stop_loss_config.trailing_stop_pct / 100.0)
        
        position_stop = PositionStopLoss(
            symbol=symbol,
            strategy_id=strategy_id,
            entry_price=entry_price,
            quantity=quantity,
            side=side,
            stop_loss_price=stop_loss_price,
            take_profit_price=take_profit_price,
            trailing_stop_price=trailing_stop_price,
            highest_price=entry_price if side.lower() == "buy" else None,
            lowest_price=entry_price if side.lower() == "sell" else None
        )
        
        self.position_stops[key] = position_stop
        
        logger.info(
            f"Added stop/profit for {symbol} ({side}): "
            f"entry={entry_price:.2f}, stop={stop_loss_price}, "
            f"target={take_profit_price}, trailing={trailing_stop_price}"
        )
        
        return position_stop
    
    def remove_position(self, symbol: str, strategy_id: str):
        key = f"{strategy_id}:{symbol}"
        if key in self.position_stops:
            del self.position_stops[key]
            logger.debug(f"Removed stop/profit tracking for {symbol}")
    
    def update_and_check(
        self,
        symbol: str,
        strategy_id: str,
        current_price: float
    ) -> Optional[str]:
        key = f"{strategy_id}:{symbol}"
        position_stop = self.position_stops.get(key)
        
        if not position_stop:
            return None
        
        if self.stop_loss_config.trailing_stop_pct:
            position_stop.update_trailing_stop(
                current_price,
                self.stop_loss_config.trailing_stop_pct
            )
        
        if position_stop.should_stop_loss(current_price):
            return "stop_loss"
        
        if position_stop.should_take_profit(current_price):
            return "take_profit"
        
        return None
    
    def get_position_stop(self, symbol: str, strategy_id: str) -> Optional[PositionStopLoss]:
        key = f"{strategy_id}:{symbol}"
        return self.position_stops.get(key)
    
    def get_all_exits(self, current_prices: Dict[str, float]) -> List[Dict]:
        exits = []
        
        for key, position_stop in self.position_stops.items():
            current_price = current_prices.get(position_stop.symbol)
            if not current_price:
                continue
            
            exit_reason = self.update_and_check(
                position_stop.symbol,
                position_stop.strategy_id,
                current_price
            )
            
            if exit_reason:
                exits.append({
                    'symbol': position_stop.symbol,
                    'strategy_id': position_stop.strategy_id,
                    'reason': exit_reason,
                    'quantity': position_stop.quantity,
                    'side': 'sell' if position_stop.side.lower() == 'buy' else 'buy'
                })
        
        return exits

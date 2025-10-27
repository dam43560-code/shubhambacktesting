from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd

from .events import FillEvent


@dataclass
class Position:
    symbol: str
    quantity: float = 0.0
    average_price: float = 0.0
    realized_pnl: float = 0.0
    
    @property
    def market_value(self) -> float:
        return self.quantity * self.average_price
    
    def update(self, side: str, quantity: float, price: float) -> float:
        if side.lower() == "buy":
            if self.quantity < 0:
                close_quantity = min(quantity, abs(self.quantity))
                realized = close_quantity * (self.average_price - price)
                self.realized_pnl += realized
                self.quantity += close_quantity
                quantity -= close_quantity
            
            if quantity > 0:
                total_cost = (self.quantity * self.average_price) + (quantity * price)
                self.quantity += quantity
                self.average_price = total_cost / self.quantity if self.quantity != 0 else 0.0
        
        else:
            if self.quantity > 0:
                close_quantity = min(quantity, self.quantity)
                realized = close_quantity * (price - self.average_price)
                self.realized_pnl += realized
                self.quantity -= close_quantity
                quantity -= close_quantity
            
            if quantity > 0:
                total_cost = (abs(self.quantity) * self.average_price) + (quantity * price)
                self.quantity -= quantity
                self.average_price = total_cost / abs(self.quantity) if self.quantity != 0 else 0.0
        
        return self.realized_pnl
    
    def unrealized_pnl(self, current_price: float) -> float:
        if self.quantity == 0:
            return 0.0
        return self.quantity * (current_price - self.average_price)
    
    def total_pnl(self, current_price: float) -> float:
        return self.realized_pnl + self.unrealized_pnl(current_price)


@dataclass
class Portfolio:
    initial_capital: float
    portfolio_id: str = "main"
    cash: float = field(init=False)
    positions: Dict[str, Position] = field(default_factory=dict)
    strategy_allocations: Dict[str, float] = field(default_factory=dict)
    trade_history: List[Dict] = field(default_factory=list)
    equity_curve: List[Dict] = field(default_factory=list)
    current_prices: Dict[str, float] = field(default_factory=dict)
    
    def __post_init__(self):
        self.cash = self.initial_capital
    
    def process_fill(self, fill: FillEvent):
        if fill.symbol not in self.positions:
            self.positions[fill.symbol] = Position(symbol=fill.symbol)
        
        position = self.positions[fill.symbol]
        cost = fill.quantity * fill.fill_price + fill.commission
        
        if fill.side.lower() == "buy":
            self.cash -= cost
        else:
            self.cash += (fill.quantity * fill.fill_price) - fill.commission
        
        realized_pnl = position.update(fill.side, fill.quantity, fill.fill_price)
        
        if fill.strategy_id not in self.strategy_allocations:
            self.strategy_allocations[fill.strategy_id] = 0.0
        
        trade_record = {
            'timestamp': fill.timestamp,
            'strategy_id': fill.strategy_id,
            'symbol': fill.symbol,
            'side': fill.side,
            'quantity': fill.quantity,
            'fill_price': fill.fill_price,
            'commission': fill.commission,
            'slippage': fill.slippage,
            'realized_pnl': realized_pnl,
            'cash_after': self.cash,
            'order_id': fill.order_id
        }
        self.trade_history.append(trade_record)
    
    def update_current_price(self, symbol: str, price: float):
        self.current_prices[symbol] = price
    
    def get_position_value(self, symbol: str) -> float:
        if symbol not in self.positions:
            return 0.0
        position = self.positions[symbol]
        current_price = self.current_prices.get(symbol, position.average_price)
        return position.quantity * current_price
    
    def get_total_positions_value(self) -> float:
        total = 0.0
        for symbol, position in self.positions.items():
            if position.quantity != 0:
                current_price = self.current_prices.get(symbol, position.average_price)
                total += position.quantity * current_price
        return total
    
    def get_total_equity(self) -> float:
        return self.cash + self.get_total_positions_value()
    
    def get_unrealized_pnl(self) -> float:
        total = 0.0
        for symbol, position in self.positions.items():
            if position.quantity != 0:
                current_price = self.current_prices.get(symbol, position.average_price)
                total += position.unrealized_pnl(current_price)
        return total
    
    def get_realized_pnl(self) -> float:
        return sum(pos.realized_pnl for pos in self.positions.values())
    
    def get_total_pnl(self) -> float:
        return self.get_realized_pnl() + self.get_unrealized_pnl()
    
    def record_equity_snapshot(self, timestamp: datetime):
        snapshot = {
            'timestamp': timestamp,
            'cash': self.cash,
            'positions_value': self.get_total_positions_value(),
            'total_equity': self.get_total_equity(),
            'realized_pnl': self.get_realized_pnl(),
            'unrealized_pnl': self.get_unrealized_pnl(),
            'total_pnl': self.get_total_pnl()
        }
        self.equity_curve.append(snapshot)
    
    def get_strategy_pnl(self, strategy_id: str) -> float:
        strategy_trades = [t for t in self.trade_history if t['strategy_id'] == strategy_id]
        return sum(t['realized_pnl'] for t in strategy_trades)
    
    def get_trades_df(self) -> pd.DataFrame:
        if not self.trade_history:
            return pd.DataFrame()
        return pd.DataFrame(self.trade_history)
    
    def get_equity_curve_df(self) -> pd.DataFrame:
        if not self.equity_curve:
            return pd.DataFrame()
        df = pd.DataFrame(self.equity_curve)
        df.set_index('timestamp', inplace=True)
        return df
    
    def get_summary(self) -> Dict:
        return {
            'portfolio_id': self.portfolio_id,
            'initial_capital': self.initial_capital,
            'final_equity': self.get_total_equity(),
            'cash': self.cash,
            'positions_value': self.get_total_positions_value(),
            'realized_pnl': self.get_realized_pnl(),
            'unrealized_pnl': self.get_unrealized_pnl(),
            'total_pnl': self.get_total_pnl(),
            'total_return_pct': (self.get_total_equity() / self.initial_capital - 1) * 100,
            'num_trades': len(self.trade_history),
            'num_positions': len([p for p in self.positions.values() if p.quantity != 0])
        }

from collections import deque
from typing import List, Dict, Optional
from datetime import datetime
import logging
import pandas as pd

from .config import EngineConfig
from .events import Event, EventType, MarketDataEvent, SignalEvent, OrderEvent, FillEvent
from .order import Order, OrderType, OrderSide, OrderStatus
from .portfolio import Portfolio
from .fill_model import FillModel

logger = logging.getLogger(__name__)


class BacktestEngine:
    def __init__(self, config: EngineConfig):
        self.config = config
        self.event_queue = deque()
        self.portfolios: Dict[str, Portfolio] = {}
        self.strategies = {}
        self.orders: Dict[str, Order] = {}
        self.current_time: Optional[datetime] = None
        self.bar_count = 0
        
        self.fill_model = FillModel(
            cost_model=config.get_cost_model(),
            slippage_model=config.get_slippage_model(),
            latency_ms=config.latency_ms,
            partial_fill_prob=config.partial_fill_prob,
            partial_fill_min_pct=config.partial_fill_min_pct
        )
        
        if config.portfolio_mode == "shared":
            self.portfolios["main"] = Portfolio(
                initial_capital=config.initial_capital,
                portfolio_id="main"
            )
        
        logger.info(f"BacktestEngine initialized with {config.portfolio_mode} portfolio mode")
    
    def register_strategy(self, strategy_id: str, strategy):
        self.strategies[strategy_id] = strategy
        
        if self.config.portfolio_mode == "isolated":
            allocation = self.config.strategy_allocations.get(
                strategy_id, 
                self.config.initial_capital / len(self.strategies)
            )
            self.portfolios[strategy_id] = Portfolio(
                initial_capital=allocation,
                portfolio_id=strategy_id
            )
        
        logger.info(f"Registered strategy: {strategy_id}")
    
    def _get_portfolio_for_strategy(self, strategy_id: str) -> Portfolio:
        if self.config.portfolio_mode == "shared":
            return self.portfolios["main"]
        else:
            return self.portfolios[strategy_id]
    
    def put_event(self, event: Event):
        self.event_queue.append(event)
    
    def _process_market_data_event(self, event: MarketDataEvent):
        self.current_time = event.timestamp
        
        for portfolio in self.portfolios.values():
            portfolio.update_current_price(event.symbol, event.close)
        
        for strategy_id, strategy in self.strategies.items():
            signals = strategy.on_market_data(event)
            if signals:
                if not isinstance(signals, list):
                    signals = [signals]
                for signal in signals:
                    self.put_event(signal)
    
    def _process_signal_event(self, event: SignalEvent):
        strategy = self.strategies.get(event.strategy_id)
        if not strategy:
            logger.warning(f"Signal from unknown strategy: {event.strategy_id}")
            return
        
        orders = strategy.on_signal(event)
        if orders:
            if not isinstance(orders, list):
                orders = [orders]
            for order_event in orders:
                self.put_event(order_event)
    
    def _process_order_event(self, event: OrderEvent):
        order = Order(
            order_id=event.order_id,
            strategy_id=event.strategy_id,
            symbol=event.symbol,
            order_type=OrderType(event.order_type.lower()),
            side=OrderSide(event.side.lower()),
            quantity=event.quantity,
            timestamp=event.timestamp,
            limit_price=event.limit_price
        )
        
        self.orders[order.order_id] = order
        logger.debug(f"Order created: {order.order_id} {order.side.value} {order.quantity} {order.symbol}")
        
        market_data = self._get_current_market_data(order.symbol)
        if market_data is None:
            logger.warning(f"No market data available for {order.symbol}, order rejected")
            order.status = OrderStatus.REJECTED
            return
        
        volatility = self._calculate_volatility(order.symbol)
        fills = self.fill_model.simulate_fill(order, market_data, volatility)
        
        if fills:
            for fill in fills:
                self.put_event(fill)
    
    def _process_fill_event(self, event: FillEvent):
        portfolio = self._get_portfolio_for_strategy(event.strategy_id)
        portfolio.process_fill(event)
        
        strategy = self.strategies.get(event.strategy_id)
        if strategy and hasattr(strategy, 'on_fill'):
            strategy.on_fill(event)
        
        logger.debug(
            f"Fill processed: {event.symbol} {event.side} {event.quantity} @ {event.fill_price:.2f} "
            f"(commission: {event.commission:.2f}, slippage: {event.slippage:.4f})"
        )
    
    def _get_current_market_data(self, symbol: str) -> Optional[MarketDataEvent]:
        return self.current_market_data.get(symbol)
    
    def _calculate_volatility(self, symbol: str) -> float:
        return 0.01
    
    def run(self, market_data: pd.DataFrame, symbols: Optional[List[str]] = None):
        logger.info("Starting backtest run")
        
        if symbols is None:
            symbols = [market_data.index.name] if market_data.index.name else ['default']
        
        self.current_market_data = {}
        
        for idx, row in market_data.iterrows():
            timestamp = idx if isinstance(idx, datetime) else pd.to_datetime(idx)
            
            for symbol in symbols:
                market_event = MarketDataEvent(
                    timestamp=timestamp,
                    symbol=symbol,
                    open=row['Open'],
                    high=row['High'],
                    low=row['Low'],
                    close=row['Close'],
                    volume=row['Volume']
                )
                
                self.current_market_data[symbol] = market_event
                self.put_event(market_event)
            
            while self.event_queue:
                event = self.event_queue.popleft()
                
                if event.event_type == EventType.MARKET_DATA:
                    self._process_market_data_event(event)
                elif event.event_type == EventType.SIGNAL:
                    self._process_signal_event(event)
                elif event.event_type == EventType.ORDER:
                    self._process_order_event(event)
                elif event.event_type == EventType.FILL:
                    self._process_fill_event(event)
            
            self.bar_count += 1
            if self.bar_count % self.config.record_equity_frequency == 0:
                for portfolio in self.portfolios.values():
                    portfolio.record_equity_snapshot(timestamp)
        
        logger.info(f"Backtest completed: {self.bar_count} bars processed")
        return self.get_results()
    
    def get_results(self) -> Dict:
        results = {
            'config': self.config,
            'portfolios': {}
        }
        
        for portfolio_id, portfolio in self.portfolios.items():
            results['portfolios'][portfolio_id] = {
                'summary': portfolio.get_summary(),
                'trades': portfolio.get_trades_df(),
                'equity_curve': portfolio.get_equity_curve_df()
            }
        
        if self.config.portfolio_mode == "shared":
            main_portfolio = self.portfolios["main"]
            results['summary'] = main_portfolio.get_summary()
            results['trades'] = main_portfolio.get_trades_df()
            results['equity_curve'] = main_portfolio.get_equity_curve_df()
        else:
            combined_trades = []
            for portfolio in self.portfolios.values():
                trades = portfolio.get_trades_df()
                if not trades.empty:
                    combined_trades.append(trades)
            
            if combined_trades:
                results['trades'] = pd.concat(combined_trades, ignore_index=True)
            else:
                results['trades'] = pd.DataFrame()
            
            total_equity = sum(p.get_total_equity() for p in self.portfolios.values())
            total_pnl = sum(p.get_total_pnl() for p in self.portfolios.values())
            total_initial = sum(p.initial_capital for p in self.portfolios.values())
            
            results['summary'] = {
                'portfolio_mode': 'isolated',
                'num_strategies': len(self.portfolios),
                'total_initial_capital': total_initial,
                'total_equity': total_equity,
                'total_pnl': total_pnl,
                'total_return_pct': (total_equity / total_initial - 1) * 100 if total_initial > 0 else 0
            }
        
        return results

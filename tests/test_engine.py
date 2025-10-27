import pytest
from datetime import datetime, timedelta
import pandas as pd
import uuid

from backtester.engine import (
    BacktestEngine, EngineConfig, MarketDataEvent, SignalEvent, 
    OrderEvent, FillEvent, Order, OrderType, OrderSide, Portfolio
)
from backtester.engine.cost_model import CostModel, SlippageModel
from backtester.engine.fill_model import FillModel
from backtester.strategy import BaseStrategy


class SimpleTestStrategy(BaseStrategy):
    def __init__(self, strategy_id: str):
        super().__init__(strategy_id)
        self.signals_generated = []
        self.orders_generated = []
        self.fills_received = []
    
    def on_market_data(self, event: MarketDataEvent):
        self.signals_generated.append(event)
        return SignalEvent(
            timestamp=event.timestamp,
            strategy_id=self.strategy_id,
            symbol=event.symbol,
            signal_type="BUY",
            strength=1.0
        )
    
    def on_signal(self, event: SignalEvent):
        self.orders_generated.append(event)
        return OrderEvent(
            timestamp=event.timestamp,
            order_id=str(uuid.uuid4()),
            strategy_id=self.strategy_id,
            symbol=event.symbol,
            order_type="market",
            side="buy",
            quantity=10
        )
    
    def on_fill(self, event: FillEvent):
        self.fills_received.append(event)


class TestOrder:
    def test_order_creation_market(self):
        order = Order(
            strategy_id="test_strategy",
            symbol="TEST",
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=100,
            timestamp=datetime.now()
        )
        
        assert order.quantity == 100
        assert order.status.value == "pending"
        assert order.filled_quantity == 0
        assert order.remaining_quantity == 100
    
    def test_order_creation_limit(self):
        order = Order(
            strategy_id="test_strategy",
            symbol="TEST",
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY,
            quantity=100,
            limit_price=50.0,
            timestamp=datetime.now()
        )
        
        assert order.limit_price == 50.0
    
    def test_order_limit_without_price_fails(self):
        with pytest.raises(ValueError):
            Order(
                strategy_id="test_strategy",
                symbol="TEST",
                order_type=OrderType.LIMIT,
                side=OrderSide.BUY,
                quantity=100,
                timestamp=datetime.now()
            )
    
    def test_order_fill_update(self):
        order = Order(
            strategy_id="test_strategy",
            symbol="TEST",
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=100,
            timestamp=datetime.now()
        )
        
        order.update_fill(50, 100.0)
        assert order.filled_quantity == 50
        assert order.average_fill_price == 100.0
        assert order.status.value == "partially_filled"
        
        order.update_fill(50, 110.0)
        assert order.filled_quantity == 100
        assert order.average_fill_price == 105.0
        assert order.status.value == "filled"


class TestCostModel:
    def test_commission_calculation(self):
        cost_model = CostModel(
            per_trade_fee=2.0,
            commission_pct=0.001,
            min_commission=1.0
        )
        
        commission = cost_model.calculate_commission(quantity=100, price=50.0)
        expected = 2.0 + (100 * 50.0 * 0.001)
        assert commission == expected
    
    def test_minimum_commission(self):
        cost_model = CostModel(
            per_trade_fee=0.0,
            commission_pct=0.0001,
            min_commission=5.0
        )
        
        commission = cost_model.calculate_commission(quantity=10, price=10.0)
        assert commission == 5.0


class TestSlippageModel:
    def test_fixed_slippage(self):
        slippage_model = SlippageModel(
            model_type="fixed",
            fixed_slippage_pct=0.001
        )
        
        buy_price = slippage_model.apply_slippage("buy", 100.0)
        assert buy_price == 100.1
        
        sell_price = slippage_model.apply_slippage("sell", 100.0)
        assert sell_price == 99.9
    
    def test_volatility_slippage(self):
        slippage_model = SlippageModel(
            model_type="volatility",
            volatility_multiplier=2.0
        )
        
        buy_price = slippage_model.apply_slippage("buy", 100.0, volatility=0.01)
        assert buy_price == 102.0
        
        sell_price = slippage_model.apply_slippage("sell", 100.0, volatility=0.01)
        assert sell_price == 98.0


class TestPortfolio:
    def test_portfolio_initialization(self):
        portfolio = Portfolio(initial_capital=100000, portfolio_id="test")
        
        assert portfolio.cash == 100000
        assert portfolio.portfolio_id == "test"
        assert len(portfolio.positions) == 0
    
    def test_process_buy_fill(self):
        portfolio = Portfolio(initial_capital=100000)
        
        fill = FillEvent(
            timestamp=datetime.now(),
            order_id="order1",
            strategy_id="test_strategy",
            symbol="TEST",
            side="buy",
            quantity=10,
            fill_price=100.0,
            commission=2.0,
            slippage=0.1
        )
        
        portfolio.process_fill(fill)
        
        assert portfolio.cash == 100000 - (10 * 100.0) - 2.0
        assert "TEST" in portfolio.positions
        assert portfolio.positions["TEST"].quantity == 10
    
    def test_process_sell_fill(self):
        portfolio = Portfolio(initial_capital=100000)
        
        buy_fill = FillEvent(
            timestamp=datetime.now(),
            order_id="order1",
            strategy_id="test_strategy",
            symbol="TEST",
            side="buy",
            quantity=10,
            fill_price=100.0,
            commission=2.0,
            slippage=0.1
        )
        portfolio.process_fill(buy_fill)
        
        sell_fill = FillEvent(
            timestamp=datetime.now(),
            order_id="order2",
            strategy_id="test_strategy",
            symbol="TEST",
            side="sell",
            quantity=10,
            fill_price=110.0,
            commission=2.0,
            slippage=0.1
        )
        portfolio.process_fill(sell_fill)
        
        assert portfolio.positions["TEST"].quantity == 0
        assert portfolio.positions["TEST"].realized_pnl == 100.0
    
    def test_equity_calculation(self):
        portfolio = Portfolio(initial_capital=100000)
        
        fill = FillEvent(
            timestamp=datetime.now(),
            order_id="order1",
            strategy_id="test_strategy",
            symbol="TEST",
            side="buy",
            quantity=10,
            fill_price=100.0,
            commission=2.0,
            slippage=0.1
        )
        portfolio.process_fill(fill)
        
        portfolio.update_current_price("TEST", 110.0)
        
        expected_equity = portfolio.cash + (10 * 110.0)
        assert portfolio.get_total_equity() == expected_equity


class TestBacktestEngine:
    def create_sample_data(self, num_bars=50):
        dates = pd.date_range(start='2023-01-01', periods=num_bars, freq='D')
        data = pd.DataFrame({
            'Open': [100 + i for i in range(num_bars)],
            'High': [101 + i for i in range(num_bars)],
            'Low': [99 + i for i in range(num_bars)],
            'Close': [100 + i for i in range(num_bars)],
            'Volume': [1000000] * num_bars
        }, index=dates)
        return data
    
    def test_engine_initialization(self):
        config = EngineConfig(initial_capital=100000)
        engine = BacktestEngine(config)
        
        assert engine.config.initial_capital == 100000
        assert "main" in engine.portfolios
    
    def test_strategy_registration(self):
        config = EngineConfig(initial_capital=100000)
        engine = BacktestEngine(config)
        
        strategy = SimpleTestStrategy("test_strategy")
        engine.register_strategy("test_strategy", strategy)
        
        assert "test_strategy" in engine.strategies
    
    def test_backtest_execution(self):
        config = EngineConfig(
            initial_capital=100000,
            commission_pct=0.001,
            fixed_slippage_pct=0.0
        )
        engine = BacktestEngine(config)
        
        strategy = SimpleTestStrategy("test_strategy")
        engine.register_strategy("test_strategy", strategy)
        
        data = self.create_sample_data(10)
        results = engine.run(data, symbols=["TEST"])
        
        assert results is not None
        assert 'summary' in results
        assert 'trades' in results
        assert 'equity_curve' in results
    
    def test_multi_strategy_shared_portfolio(self):
        config = EngineConfig(
            initial_capital=100000,
            portfolio_mode="shared",
            commission_pct=0.001
        )
        engine = BacktestEngine(config)
        
        strategy1 = SimpleTestStrategy("strategy1")
        strategy2 = SimpleTestStrategy("strategy2")
        
        engine.register_strategy("strategy1", strategy1)
        engine.register_strategy("strategy2", strategy2)
        
        data = self.create_sample_data(10)
        results = engine.run(data, symbols=["TEST"])
        
        assert len(engine.portfolios) == 1
        assert "main" in engine.portfolios
    
    def test_multi_strategy_isolated_portfolios(self):
        config = EngineConfig(
            initial_capital=100000,
            portfolio_mode="isolated",
            strategy_allocations={
                "strategy1": 50000,
                "strategy2": 50000
            },
            commission_pct=0.001
        )
        engine = BacktestEngine(config)
        
        strategy1 = SimpleTestStrategy("strategy1")
        strategy2 = SimpleTestStrategy("strategy2")
        
        engine.register_strategy("strategy1", strategy1)
        engine.register_strategy("strategy2", strategy2)
        
        data = self.create_sample_data(10)
        results = engine.run(data, symbols=["TEST"])
        
        assert len(engine.portfolios) == 2
        assert "strategy1" in engine.portfolios
        assert "strategy2" in engine.portfolios
        assert engine.portfolios["strategy1"].initial_capital == 50000
        assert engine.portfolios["strategy2"].initial_capital == 50000
    
    def test_costs_applied(self):
        config = EngineConfig(
            initial_capital=100000,
            commission_pct=0.01,
            per_trade_fee=10.0,
            fixed_slippage_pct=0.001
        )
        engine = BacktestEngine(config)
        
        strategy = SimpleTestStrategy("test_strategy")
        engine.register_strategy("test_strategy", strategy)
        
        data = self.create_sample_data(5)
        results = engine.run(data, symbols=["TEST"])
        
        trades_df = results['trades']
        assert not trades_df.empty
        assert (trades_df['commission'] > 0).any()
        assert (trades_df['slippage'] > 0).any()


class TestFillModel:
    def test_market_order_fill(self):
        cost_model = CostModel(per_trade_fee=1.0, commission_pct=0.001)
        slippage_model = SlippageModel(model_type="fixed", fixed_slippage_pct=0.001)
        fill_model = FillModel(cost_model, slippage_model)
        
        order = Order(
            strategy_id="test",
            symbol="TEST",
            order_type=OrderType.MARKET,
            side=OrderSide.BUY,
            quantity=10,
            timestamp=datetime.now()
        )
        
        market_data = MarketDataEvent(
            timestamp=datetime.now(),
            symbol="TEST",
            open=100.0,
            high=101.0,
            low=99.0,
            close=100.0,
            volume=1000000
        )
        
        fills = fill_model.simulate_fill(order, market_data)
        
        assert fills is not None
        assert len(fills) == 1
        assert fills[0].quantity == 10
    
    def test_limit_order_fill_condition(self):
        cost_model = CostModel()
        slippage_model = SlippageModel()
        fill_model = FillModel(cost_model, slippage_model)
        
        buy_order = Order(
            strategy_id="test",
            symbol="TEST",
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY,
            quantity=10,
            limit_price=99.0,
            timestamp=datetime.now()
        )
        
        market_data = MarketDataEvent(
            timestamp=datetime.now(),
            symbol="TEST",
            open=100.0,
            high=101.0,
            low=98.0,
            close=100.0,
            volume=1000000
        )
        
        fills = fill_model.simulate_fill(buy_order, market_data)
        assert fills is not None
        
        market_data_no_fill = MarketDataEvent(
            timestamp=datetime.now(),
            symbol="TEST",
            open=100.0,
            high=101.0,
            low=99.5,
            close=100.0,
            volume=1000000
        )
        
        buy_order2 = Order(
            strategy_id="test",
            symbol="TEST",
            order_type=OrderType.LIMIT,
            side=OrderSide.BUY,
            quantity=10,
            limit_price=99.0,
            timestamp=datetime.now()
        )
        
        fills = fill_model.simulate_fill(buy_order2, market_data_no_fill)
        assert fills is None

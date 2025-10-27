import unittest
from datetime import datetime
from backtester.risk import (
    RiskManager,
    RiskConfig,
    StrategyRiskConfig,
    PositionSizingMethod,
    StopLossConfig,
    TakeProfitConfig
)


class TestRiskIntegration(unittest.TestCase):
    def test_full_trade_lifecycle(self):
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
            percent_equity=10.0,
            max_concurrent_positions=3,
            max_drawdown_pct=20.0,
            stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=5.0),
            take_profit_config=TakeProfitConfig(enabled=True, take_profit_pct=15.0)
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        portfolio_equity = 100000.0
        cash = 100000.0
        positions = {}
        
        manager.update_equity("strategy1", portfolio_equity)
        
        symbols = ["AAPL", "GOOGL", "MSFT", "TSLA"]
        prices = [150.0, 120.0, 100.0, 200.0]
        
        opened_positions = []
        
        for symbol, price in zip(symbols, prices):
            size = manager.calculate_position_size(
                strategy_id="strategy1",
                symbol=symbol,
                signal_strength=1.0,
                current_price=price,
                available_capital=cash,
                portfolio_equity=portfolio_equity,
                num_positions=len(positions)
            )
            
            if size > 0:
                cost = size * price
                cash -= cost
                positions[symbol] = {'quantity': size, 'entry_price': price}
                opened_positions.append(symbol)
                
                manager.on_position_opened(
                    strategy_id="strategy1",
                    symbol=symbol,
                    entry_price=price,
                    quantity=size,
                    side="buy"
                )
        
        self.assertEqual(len(positions), 3)
        self.assertNotIn("TSLA", positions)
        
        result = manager.check_stops_and_targets("strategy1", "AAPL", 172.5)
        self.assertEqual(result, "take_profit")
        
        result = manager.check_stops_and_targets("strategy1", "GOOGL", 113.0)
        self.assertEqual(result, "stop_loss")
        
        result = manager.check_stops_and_targets("strategy1", "MSFT", 103.0)
        self.assertIsNone(result)
        
        manager.on_position_closed("strategy1", "AAPL")
        manager.on_position_closed("strategy1", "GOOGL")
        
        new_size = manager.calculate_position_size(
            strategy_id="strategy1",
            symbol="TSLA",
            signal_strength=1.0,
            current_price=200.0,
            available_capital=cash + 172.5 * positions["AAPL"]['quantity'] + 113.0 * positions["GOOGL"]['quantity'],
            portfolio_equity=portfolio_equity,
            num_positions=1
        )
        
        self.assertGreater(new_size, 0)
    
    def test_drawdown_protection(self):
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0,
            max_drawdown_pct=15.0
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        initial_equity = 100000.0
        manager.update_equity("strategy1", initial_equity)
        
        size = manager.calculate_position_size(
            strategy_id="strategy1",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=initial_equity,
            num_positions=0
        )
        self.assertEqual(size, 100.0)
        
        manager.update_equity("strategy1", 84000.0)
        
        self.assertTrue(manager.is_trading_blocked("strategy1"))
        
        size = manager.calculate_position_size(
            strategy_id="strategy1",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=84000.0,
            num_positions=0
        )
        self.assertEqual(size, 0.0)
        
        manager.update_equity("strategy1", 105000.0)
        
        self.assertFalse(manager.is_trading_blocked("strategy1"))
        
        size = manager.calculate_position_size(
            strategy_id="strategy1",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=105000.0,
            num_positions=0
        )
        self.assertEqual(size, 100.0)
    
    def test_multiple_strategies(self):
        default_risk = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=50.0
        )
        
        aggressive_risk = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=200.0,
            max_concurrent_positions=2
        )
        
        conservative_risk = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=25.0,
            max_concurrent_positions=10
        )
        
        manager = RiskManager(
            default_risk_config=default_risk,
            strategy_risk_configs={
                "aggressive": StrategyRiskConfig("aggressive", aggressive_risk),
                "conservative": StrategyRiskConfig("conservative", conservative_risk)
            }
        )
        
        size1 = manager.calculate_position_size(
            strategy_id="default_strat",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size1, 50.0)
        
        size2 = manager.calculate_position_size(
            strategy_id="aggressive",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size2, 200.0)
        
        size3 = manager.calculate_position_size(
            strategy_id="conservative",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size3, 25.0)
        
        size4 = manager.calculate_position_size(
            strategy_id="aggressive",
            symbol="GOOGL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=2
        )
        self.assertEqual(size4, 0.0)
    
    def test_trailing_stop_functionality(self):
        risk_config = RiskConfig(
            stop_loss_config=StopLossConfig(enabled=True, trailing_stop_pct=5.0)
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.on_position_opened(
            strategy_id="strategy1",
            symbol="AAPL",
            entry_price=100.0,
            quantity=100,
            side="buy"
        )
        
        result = manager.check_stops_and_targets("strategy1", "AAPL", 105.0)
        self.assertIsNone(result)
        
        result = manager.check_stops_and_targets("strategy1", "AAPL", 110.0)
        self.assertIsNone(result)
        
        result = manager.check_stops_and_targets("strategy1", "AAPL", 115.0)
        self.assertIsNone(result)
        
        stop_manager = manager.get_stop_loss_manager("strategy1")
        position_stop = stop_manager.get_position_stop("AAPL", "strategy1")
        self.assertIsNotNone(position_stop)
        self.assertIsNotNone(position_stop.trailing_stop_price)
        self.assertGreater(position_stop.trailing_stop_price, 100.0)
        
        result = manager.check_stops_and_targets("strategy1", "AAPL", 108.0)
        self.assertEqual(result, "stop_loss")


if __name__ == '__main__':
    unittest.main()

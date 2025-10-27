import unittest
from datetime import datetime
from backtester.risk import (
    RiskConfig,
    StrategyRiskConfig,
    RiskManager,
    PositionSizingMethod,
    StopLossConfig,
    TakeProfitConfig,
    FixedPositionSizer,
    PercentEquityPositionSizer,
    KellyPositionSizer
)


class TestPositionSizers(unittest.TestCase):
    def test_fixed_position_sizer(self):
        sizer = FixedPositionSizer(fixed_quantity=100)
        
        size = sizer.calculate_position_size(
            symbol="AAPL",
            signal_strength=1.0,
            current_price=150.0,
            available_capital=50000.0,
            portfolio_equity=100000.0
        )
        
        self.assertEqual(size, 100.0)
        
        size = sizer.calculate_position_size(
            symbol="AAPL",
            signal_strength=0.5,
            current_price=150.0,
            available_capital=50000.0,
            portfolio_equity=100000.0
        )
        
        self.assertEqual(size, 50.0)
    
    def test_percent_equity_sizer(self):
        sizer = PercentEquityPositionSizer(percent=10.0)
        
        size = sizer.calculate_position_size(
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0
        )
        
        expected = 100000.0 * 0.1 / 100.0
        self.assertEqual(size, expected)
        
        size = sizer.calculate_position_size(
            symbol="AAPL",
            signal_strength=0.5,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0
        )
        
        expected = 100000.0 * 0.1 * 0.5 / 100.0
        self.assertEqual(size, expected)
    
    def test_percent_equity_limited_by_capital(self):
        sizer = PercentEquityPositionSizer(percent=50.0)
        
        size = sizer.calculate_position_size(
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=10000.0,
            portfolio_equity=100000.0
        )
        
        self.assertEqual(size, 100.0)
    
    def test_kelly_sizer_with_params(self):
        sizer = KellyPositionSizer(
            win_rate=0.6,
            win_loss_ratio=2.0,
            max_kelly_fraction=0.25
        )
        
        size = sizer.calculate_position_size(
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0
        )
        
        self.assertGreater(size, 0)
        self.assertLessEqual(size * 100.0, 100000.0 * 0.25)
    
    def test_kelly_sizer_with_metadata(self):
        sizer = KellyPositionSizer(
            max_kelly_fraction=0.25,
            default_fraction=0.02
        )
        
        size = sizer.calculate_position_size(
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            metadata={'win_rate': 0.7, 'win_loss_ratio': 2.5}
        )
        
        self.assertGreater(size, 0)


class TestStopLoss(unittest.TestCase):
    def test_stop_loss_long_position(self):
        config = StopLossConfig(enabled=True, stop_loss_pct=5.0)
        risk_config = RiskConfig(stop_loss_config=config)
        
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.on_position_opened(
            strategy_id="test_strategy",
            symbol="AAPL",
            entry_price=100.0,
            quantity=100,
            side="buy"
        )
        
        result = manager.check_stops_and_targets("test_strategy", "AAPL", 96.0)
        self.assertIsNone(result)
        
        result = manager.check_stops_and_targets("test_strategy", "AAPL", 94.0)
        self.assertEqual(result, "stop_loss")
    
    def test_stop_loss_short_position(self):
        config = StopLossConfig(enabled=True, stop_loss_pct=5.0)
        risk_config = RiskConfig(stop_loss_config=config)
        
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.on_position_opened(
            strategy_id="test_strategy",
            symbol="AAPL",
            entry_price=100.0,
            quantity=100,
            side="sell"
        )
        
        result = manager.check_stops_and_targets("test_strategy", "AAPL", 104.0)
        self.assertIsNone(result)
        
        result = manager.check_stops_and_targets("test_strategy", "AAPL", 106.0)
        self.assertEqual(result, "stop_loss")
    
    def test_trailing_stop_long(self):
        config = StopLossConfig(enabled=True, trailing_stop_pct=5.0)
        risk_config = RiskConfig(stop_loss_config=config)
        
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.on_position_opened(
            strategy_id="test_strategy",
            symbol="AAPL",
            entry_price=100.0,
            quantity=100,
            side="buy"
        )
        
        result = manager.check_stops_and_targets("test_strategy", "AAPL", 110.0)
        self.assertIsNone(result)
        
        result = manager.check_stops_and_targets("test_strategy", "AAPL", 103.0)
        self.assertEqual(result, "stop_loss")
    
    def test_take_profit_long(self):
        config = TakeProfitConfig(enabled=True, take_profit_pct=10.0)
        risk_config = RiskConfig(take_profit_config=config)
        
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.on_position_opened(
            strategy_id="test_strategy",
            symbol="AAPL",
            entry_price=100.0,
            quantity=100,
            side="buy"
        )
        
        result = manager.check_stops_and_targets("test_strategy", "AAPL", 109.0)
        self.assertIsNone(result)
        
        result = manager.check_stops_and_targets("test_strategy", "AAPL", 111.0)
        self.assertEqual(result, "take_profit")


class TestRiskManager(unittest.TestCase):
    def test_max_concurrent_positions(self):
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0,
            max_concurrent_positions=2
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        size1 = manager.calculate_position_size(
            strategy_id="test_strategy",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size1, 100.0)
        
        size2 = manager.calculate_position_size(
            strategy_id="test_strategy",
            symbol="GOOGL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=1
        )
        self.assertEqual(size2, 100.0)
        
        size3 = manager.calculate_position_size(
            strategy_id="test_strategy",
            symbol="MSFT",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=2
        )
        self.assertEqual(size3, 0.0)
    
    def test_max_capital_per_trade(self):
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
            percent_equity=50.0,
            max_capital_per_trade=10000.0
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        size = manager.calculate_position_size(
            strategy_id="test_strategy",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        self.assertEqual(size, 100.0)
    
    def test_max_capital_per_trade_pct(self):
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
            percent_equity=50.0,
            max_capital_per_trade_pct=10.0
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        size = manager.calculate_position_size(
            strategy_id="test_strategy",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        self.assertEqual(size, 100.0)
    
    def test_max_drawdown_blocking(self):
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0,
            max_drawdown_pct=10.0
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.update_equity("test_strategy", 100000.0)
        
        size = manager.calculate_position_size(
            strategy_id="test_strategy",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size, 100.0)
        
        manager.update_equity("test_strategy", 89000.0)
        
        self.assertTrue(manager.is_trading_blocked("test_strategy"))
        
        size = manager.calculate_position_size(
            strategy_id="test_strategy",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=89000.0,
            num_positions=0
        )
        self.assertEqual(size, 0.0)
        
        manager.update_equity("test_strategy", 105000.0)
        self.assertFalse(manager.is_trading_blocked("test_strategy"))
    
    def test_min_position_size(self):
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
            percent_equity=0.001,
            min_position_size=10.0
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        size = manager.calculate_position_size(
            strategy_id="test_strategy",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        self.assertEqual(size, 0.0)
    
    def test_strategy_specific_risk_config(self):
        default_risk = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0
        )
        
        aggressive_risk = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=200.0
        )
        
        manager = RiskManager(
            default_risk_config=default_risk,
            strategy_risk_configs={
                "aggressive_strategy": StrategyRiskConfig(
                    strategy_id="aggressive_strategy",
                    risk_config=aggressive_risk
                )
            }
        )
        
        size1 = manager.calculate_position_size(
            strategy_id="default_strategy",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size1, 100.0)
        
        size2 = manager.calculate_position_size(
            strategy_id="aggressive_strategy",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size2, 200.0)


if __name__ == '__main__':
    unittest.main()

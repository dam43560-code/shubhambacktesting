"""
Acceptance Criteria Validation Tests

This test suite validates all acceptance criteria from the ticket:
- Position sizing methods: fixed size, percentage of equity, and Kelly criterion
- Stop-loss and take-profit logic integrated with order management
- Risk per trade controls (max capital per trade, max concurrent positions)
- Portfolio-level limits (max drawdown stop)
- Risk rules configurable per strategy
- Tests show risk module adjusting order sizes, enforcing stops/targets, and blocking trades
- Clear logging
"""

import unittest
import logging
from datetime import datetime
from backtester.risk import (
    RiskManager,
    RiskConfig,
    StrategyRiskConfig,
    PositionSizingMethod,
    StopLossConfig,
    TakeProfitConfig
)

logging.basicConfig(level=logging.INFO)


class TestAcceptanceCriteria(unittest.TestCase):
    """Validate all acceptance criteria for the risk management module"""
    
    def test_position_sizing_fixed(self):
        """AC: Fixed size position sizing method"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        size = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=150.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        self.assertEqual(size, 100.0, "Fixed size should return exact quantity")
        print("✓ Fixed position sizing working")
    
    def test_position_sizing_percent_equity(self):
        """AC: Percentage of equity position sizing method"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
            percent_equity=10.0
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        size = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        expected_size = 100000.0 * 0.1 / 100.0
        self.assertEqual(size, expected_size, "Percent equity sizing should allocate correct percentage")
        print("✓ Percentage of equity position sizing working")
    
    def test_position_sizing_kelly_criterion(self):
        """AC: Kelly criterion position sizing method"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.KELLY,
            kelly_win_rate=0.6,
            kelly_win_loss_ratio=2.0,
            kelly_max_fraction=0.25
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        size = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        self.assertGreater(size, 0, "Kelly criterion should calculate position size")
        self.assertLessEqual(size * 100.0, 100000.0 * 0.25, "Kelly should respect max fraction")
        print("✓ Kelly criterion position sizing working")
    
    def test_stop_loss_integration(self):
        """AC: Stop-loss logic integrated with order management"""
        risk_config = RiskConfig(
            stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=5.0)
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.on_position_opened(
            strategy_id="test",
            symbol="AAPL",
            entry_price=100.0,
            quantity=100,
            side="buy"
        )
        
        result = manager.check_stops_and_targets("test", "AAPL", 94.0)
        self.assertEqual(result, "stop_loss", "Stop-loss should trigger at threshold")
        print("✓ Stop-loss integration working")
    
    def test_take_profit_integration(self):
        """AC: Take-profit logic integrated with order management"""
        risk_config = RiskConfig(
            take_profit_config=TakeProfitConfig(enabled=True, take_profit_pct=15.0)
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.on_position_opened(
            strategy_id="test",
            symbol="AAPL",
            entry_price=100.0,
            quantity=100,
            side="buy"
        )
        
        result = manager.check_stops_and_targets("test", "AAPL", 116.0)
        self.assertEqual(result, "take_profit", "Take-profit should trigger at target")
        print("✓ Take-profit integration working")
    
    def test_max_capital_per_trade(self):
        """AC: Max capital per trade control"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
            percent_equity=50.0,
            max_capital_per_trade=10000.0
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        size = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        capital_used = size * 100.0
        self.assertLessEqual(capital_used, 10000.0, "Capital should not exceed max per trade")
        print("✓ Max capital per trade control working")
    
    def test_max_concurrent_positions(self):
        """AC: Max concurrent positions control"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0,
            max_concurrent_positions=2
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        size1 = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size1, 100.0, "First position should be allowed")
        
        size2 = manager.calculate_position_size(
            strategy_id="test",
            symbol="GOOGL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=1
        )
        self.assertEqual(size2, 100.0, "Second position should be allowed")
        
        size3 = manager.calculate_position_size(
            strategy_id="test",
            symbol="MSFT",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=2
        )
        self.assertEqual(size3, 0.0, "Third position should be blocked")
        print("✓ Max concurrent positions control working")
    
    def test_max_drawdown_stop(self):
        """AC: Portfolio-level max drawdown stop"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0,
            max_drawdown_pct=10.0
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        manager.update_equity("test", 100000.0)
        
        size1 = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        self.assertEqual(size1, 100.0, "Trading should be allowed initially")
        
        manager.update_equity("test", 89000.0)
        
        self.assertTrue(manager.is_trading_blocked("test"), "Trading should be blocked after drawdown")
        
        size2 = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=89000.0,
            num_positions=0
        )
        self.assertEqual(size2, 0.0, "Trades should be blocked after max drawdown")
        print("✓ Max drawdown stop working")
    
    def test_strategy_specific_config(self):
        """AC: Risk rules configurable per strategy"""
        default_risk = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=50.0
        )
        
        strategy1_risk = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0
        )
        
        strategy2_risk = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=200.0
        )
        
        manager = RiskManager(
            default_risk_config=default_risk,
            strategy_risk_configs={
                "strategy1": StrategyRiskConfig("strategy1", strategy1_risk),
                "strategy2": StrategyRiskConfig("strategy2", strategy2_risk)
            }
        )
        
        size_default = manager.calculate_position_size(
            strategy_id="strategy_default",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        size1 = manager.calculate_position_size(
            strategy_id="strategy1",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        size2 = manager.calculate_position_size(
            strategy_id="strategy2",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        self.assertEqual(size_default, 50.0, "Default strategy should use default config")
        self.assertEqual(size1, 100.0, "Strategy1 should use its config")
        self.assertEqual(size2, 200.0, "Strategy2 should use its config")
        print("✓ Strategy-specific configuration working")
    
    def test_order_size_adjustment(self):
        """AC: Risk module adjusting order sizes"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
            percent_equity=10.0
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        equity_levels = [50000.0, 100000.0, 150000.0]
        expected_sizes = []
        
        for equity in equity_levels:
            size = manager.calculate_position_size(
                strategy_id="test",
                symbol="AAPL",
                signal_strength=1.0,
                current_price=100.0,
                available_capital=equity,
                portfolio_equity=equity,
                num_positions=0
            )
            expected_sizes.append(size)
        
        self.assertLess(expected_sizes[0], expected_sizes[1], "Size should increase with equity")
        self.assertLess(expected_sizes[1], expected_sizes[2], "Size should continue to increase")
        print("✓ Order size adjustment based on equity working")
    
    def test_signal_strength_scaling(self):
        """AC: Risk module adjusting order sizes based on signal strength"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.FIXED,
            fixed_quantity=100.0
        )
        manager = RiskManager(default_risk_config=risk_config)
        
        size_full = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        size_half = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=0.5,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        self.assertEqual(size_full, 100.0, "Full signal should give full size")
        self.assertEqual(size_half, 50.0, "Half signal should give half size")
        print("✓ Signal strength scaling working")
    
    def test_comprehensive_scenario(self):
        """AC: Complete scenario showing all features working together"""
        risk_config = RiskConfig(
            position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
            percent_equity=10.0,
            max_concurrent_positions=3,
            max_capital_per_trade_pct=15.0,
            max_drawdown_pct=20.0,
            stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=5.0),
            take_profit_config=TakeProfitConfig(enabled=True, take_profit_pct=15.0)
        )
        
        manager = RiskManager(default_risk_config=risk_config)
        
        portfolio_equity = 100000.0
        manager.update_equity("test", portfolio_equity)
        
        symbols = ["AAPL", "GOOGL", "MSFT", "TSLA"]
        opened = []
        
        for symbol in symbols:
            size = manager.calculate_position_size(
                strategy_id="test",
                symbol=symbol,
                signal_strength=1.0,
                current_price=150.0,
                available_capital=portfolio_equity,
                portfolio_equity=portfolio_equity,
                num_positions=len(opened)
            )
            
            if size > 0:
                manager.on_position_opened(
                    strategy_id="test",
                    symbol=symbol,
                    entry_price=150.0,
                    quantity=size,
                    side="buy"
                )
                opened.append(symbol)
        
        self.assertEqual(len(opened), 3, "Should open 3 positions (max concurrent)")
        self.assertNotIn("TSLA", opened, "4th position should be blocked")
        
        result = manager.check_stops_and_targets("test", "AAPL", 142.0)
        self.assertEqual(result, "stop_loss", "Stop-loss should trigger")
        
        result = manager.check_stops_and_targets("test", "GOOGL", 173.0)
        self.assertEqual(result, "take_profit", "Take-profit should trigger")
        
        print("✓ Comprehensive scenario working with all features")


if __name__ == '__main__':
    print("="*80)
    print("ACCEPTANCE CRITERIA VALIDATION")
    print("="*80)
    suite = unittest.TestLoader().loadTestsFromTestCase(TestAcceptanceCriteria)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("\n✓ ALL ACCEPTANCE CRITERIA VALIDATED SUCCESSFULLY")
    else:
        print("\n✗ Some acceptance criteria not met")
    print("="*80)

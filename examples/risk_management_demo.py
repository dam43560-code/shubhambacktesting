import logging
from datetime import datetime
from backtester.risk import (
    RiskConfig,
    StrategyRiskConfig,
    RiskManager,
    PositionSizingMethod,
    StopLossConfig,
    TakeProfitConfig
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def demo_position_sizing():
    logger.info("\n" + "="*80)
    logger.info("DEMO 1: Position Sizing Methods")
    logger.info("="*80)
    
    logger.info("\n--- Fixed Position Sizing ---")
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
    logger.info(f"Fixed size (100 shares): {size} shares")
    
    logger.info("\n--- Percentage of Equity Sizing ---")
    risk_config = RiskConfig(
        position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
        percent_equity=10.0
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
    logger.info(f"10% of equity ($100k @ $150/share): {size:.2f} shares")
    
    logger.info("\n--- Kelly Criterion Sizing ---")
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
        current_price=150.0,
        available_capital=50000.0,
        portfolio_equity=100000.0,
        num_positions=0
    )
    logger.info(f"Kelly criterion (60% win rate, 2:1 ratio): {size:.2f} shares")


def demo_stop_loss_take_profit():
    logger.info("\n" + "="*80)
    logger.info("DEMO 2: Stop-Loss and Take-Profit")
    logger.info("="*80)
    
    logger.info("\n--- Stop-Loss on Long Position ---")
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
    
    logger.info("Position opened: AAPL @ $100, stop at $95")
    
    for price in [98.0, 96.0, 94.0]:
        result = manager.check_stops_and_targets("test", "AAPL", price)
        logger.info(f"Price ${price}: {result or 'No action'}")
    
    manager.on_position_closed("test", "AAPL")
    
    logger.info("\n--- Trailing Stop on Long Position ---")
    risk_config = RiskConfig(
        stop_loss_config=StopLossConfig(enabled=True, trailing_stop_pct=5.0)
    )
    manager = RiskManager(default_risk_config=risk_config)
    
    manager.on_position_opened(
        strategy_id="test",
        symbol="GOOGL",
        entry_price=100.0,
        quantity=50,
        side="buy"
    )
    
    logger.info("Position opened: GOOGL @ $100, trailing stop @ 5%")
    
    prices = [105.0, 110.0, 115.0, 108.0]
    for price in prices:
        result = manager.check_stops_and_targets("test", "GOOGL", price)
        stop_manager = manager.get_stop_loss_manager("test")
        position_stop = stop_manager.get_position_stop("GOOGL", "test")
        trailing_stop = position_stop.trailing_stop_price if position_stop else None
        stop_str = f"${trailing_stop:.2f}" if trailing_stop else "N/A"
        logger.info(f"Price ${price}: trailing stop {stop_str}, {result or 'No action'}")
    
    manager.on_position_closed("test", "GOOGL")
    
    logger.info("\n--- Take-Profit on Long Position ---")
    risk_config = RiskConfig(
        take_profit_config=TakeProfitConfig(enabled=True, take_profit_pct=15.0)
    )
    manager = RiskManager(default_risk_config=risk_config)
    
    manager.on_position_opened(
        strategy_id="test",
        symbol="MSFT",
        entry_price=100.0,
        quantity=75,
        side="buy"
    )
    
    logger.info("Position opened: MSFT @ $100, target at $115")
    
    for price in [105.0, 110.0, 115.0, 120.0]:
        result = manager.check_stops_and_targets("test", "MSFT", price)
        logger.info(f"Price ${price}: {result or 'No action'}")
        if result:
            break


def demo_risk_controls():
    logger.info("\n" + "="*80)
    logger.info("DEMO 3: Risk Controls")
    logger.info("="*80)
    
    logger.info("\n--- Max Concurrent Positions ---")
    risk_config = RiskConfig(
        position_sizing_method=PositionSizingMethod.FIXED,
        fixed_quantity=100.0,
        max_concurrent_positions=3
    )
    manager = RiskManager(default_risk_config=risk_config)
    
    for i, symbol in enumerate(["AAPL", "GOOGL", "MSFT", "TSLA"]):
        size = manager.calculate_position_size(
            strategy_id="test",
            symbol=symbol,
            signal_strength=1.0,
            current_price=100.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=i
        )
        logger.info(f"{symbol} (position #{i+1}): {size} shares {'✓ ALLOWED' if size > 0 else '✗ BLOCKED'}")
    
    logger.info("\n--- Max Capital Per Trade ---")
    risk_config = RiskConfig(
        position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
        percent_equity=30.0,
        max_capital_per_trade=15000.0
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
    capital_used = size * 150.0
    logger.info(f"Position size: {size:.2f} shares (${capital_used:.2f})")
    logger.info(f"Max capital per trade: $15,000 - {'✓ ENFORCED' if capital_used <= 15000 else '✗ VIOLATED'}")
    
    logger.info("\n--- Max Drawdown Stop ---")
    risk_config = RiskConfig(
        position_sizing_method=PositionSizingMethod.FIXED,
        fixed_quantity=100.0,
        max_drawdown_pct=15.0
    )
    manager = RiskManager(default_risk_config=risk_config)
    
    logger.info("Starting equity: $100,000")
    manager.update_equity("test", 100000.0)
    
    equity_levels = [95000.0, 90000.0, 85000.0, 84000.0, 110000.0, 80000.0]
    
    for equity in equity_levels:
        manager.update_equity("test", equity)
        drawdown_info = manager.get_drawdown_info("test")
        
        size = manager.calculate_position_size(
            strategy_id="test",
            symbol="AAPL",
            signal_strength=1.0,
            current_price=100.0,
            available_capital=equity * 0.5,
            portfolio_equity=equity,
            num_positions=0
        )
        
        status = "✗ BLOCKED" if drawdown_info['trading_blocked'] else "✓ ALLOWED"
        logger.info(
            f"Equity: ${equity:,.0f}, Drawdown: {drawdown_info['current_drawdown_pct']:.1f}% - "
            f"Trading {status}"
        )


def demo_strategy_specific_config():
    logger.info("\n" + "="*80)
    logger.info("DEMO 4: Strategy-Specific Risk Configuration")
    logger.info("="*80)
    
    default_risk = RiskConfig(
        position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
        percent_equity=5.0,
        max_concurrent_positions=5
    )
    
    aggressive_risk = RiskConfig(
        position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
        percent_equity=15.0,
        max_concurrent_positions=3,
        stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=10.0)
    )
    
    conservative_risk = RiskConfig(
        position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
        percent_equity=3.0,
        max_concurrent_positions=10,
        stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=3.0)
    )
    
    manager = RiskManager(
        default_risk_config=default_risk,
        strategy_risk_configs={
            "aggressive": StrategyRiskConfig(
                strategy_id="aggressive",
                risk_config=aggressive_risk
            ),
            "conservative": StrategyRiskConfig(
                strategy_id="conservative",
                risk_config=conservative_risk
            )
        }
    )
    
    strategies = [
        ("default", "Default Strategy"),
        ("aggressive", "Aggressive Strategy"),
        ("conservative", "Conservative Strategy")
    ]
    
    for strategy_id, name in strategies:
        size = manager.calculate_position_size(
            strategy_id=strategy_id,
            symbol="AAPL",
            signal_strength=1.0,
            current_price=150.0,
            available_capital=50000.0,
            portfolio_equity=100000.0,
            num_positions=0
        )
        
        risk_config = manager.get_risk_config(strategy_id)
        capital_used = size * 150.0
        
        logger.info(
            f"\n{name}:"
        )
        logger.info(f"  - Position size: {size:.2f} shares (${capital_used:,.2f})")
        logger.info(f"  - Equity allocation: {risk_config.percent_equity}%")
        logger.info(f"  - Max positions: {risk_config.max_concurrent_positions}")
        if risk_config.stop_loss_config.enabled:
            logger.info(f"  - Stop loss: {risk_config.stop_loss_config.stop_loss_pct}%")


def demo_comprehensive_scenario():
    logger.info("\n" + "="*80)
    logger.info("DEMO 5: Comprehensive Trading Scenario")
    logger.info("="*80)
    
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
    cash = 100000.0
    positions = {}
    
    logger.info(f"Starting portfolio: ${portfolio_equity:,.0f}")
    logger.info("Risk settings: 10% equity per trade, max 3 positions, 5% stop-loss, 15% take-profit")
    
    logger.info("\n--- Opening Positions ---")
    
    trades = [
        ("AAPL", 150.0),
        ("GOOGL", 120.0),
        ("MSFT", 100.0),
        ("TSLA", 200.0)
    ]
    
    for symbol, price in trades:
        size = manager.calculate_position_size(
            strategy_id="main",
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
            
            manager.on_position_opened(
                strategy_id="main",
                symbol=symbol,
                entry_price=price,
                quantity=size,
                side="buy"
            )
            
            logger.info(f"✓ Opened {symbol}: {size:.2f} shares @ ${price:.2f} (cost: ${cost:,.2f})")
        else:
            logger.info(f"✗ Blocked {symbol}: Position limit reached")
    
    logger.info(f"\nCash remaining: ${cash:,.2f}")
    logger.info(f"Positions: {len(positions)}")
    
    logger.info("\n--- Market Movement & Risk Checks ---")
    
    price_scenarios = [
        {"AAPL": 155.0, "GOOGL": 118.0, "MSFT": 105.0},
        {"AAPL": 160.0, "GOOGL": 113.0, "MSFT": 110.0},
        {"AAPL": 172.5, "GOOGL": 110.0, "MSFT": 115.0},
    ]
    
    for i, prices in enumerate(price_scenarios, 1):
        logger.info(f"\nScenario {i}:")
        
        for symbol, price in prices.items():
            if symbol in positions:
                result = manager.check_stops_and_targets("main", symbol, price)
                entry = positions[symbol]['entry_price']
                pnl_pct = ((price - entry) / entry) * 100
                
                logger.info(f"  {symbol}: ${price:.2f} (P&L: {pnl_pct:+.1f}%) - {result or 'Holding'}")
                
                if result:
                    exit_value = positions[symbol]['quantity'] * price
                    cash += exit_value
                    manager.on_position_closed("main", symbol)
                    del positions[symbol]
                    logger.info(f"    → Position closed (${exit_value:,.2f} returned to cash)")
        
        positions_value = sum(
            positions[s]['quantity'] * prices.get(s, positions[s]['entry_price'])
            for s in positions
        )
        current_equity = cash + positions_value
        manager.update_equity("main", current_equity)
        
        logger.info(f"  Portfolio equity: ${current_equity:,.2f} ({((current_equity/portfolio_equity - 1) * 100):+.1f}%)")
    
    logger.info("\n--- Final Summary ---")
    final_equity = cash + sum(
        positions[s]['quantity'] * price_scenarios[-1].get(s, positions[s]['entry_price'])
        for s in positions
    )
    logger.info(f"Final equity: ${final_equity:,.2f}")
    logger.info(f"Total return: {((final_equity/portfolio_equity - 1) * 100):+.1f}%")
    logger.info(f"Open positions: {len(positions)}")
    logger.info(f"Cash: ${cash:,.2f}")


def main():
    logger.info("="*80)
    logger.info("RISK MANAGEMENT MODULE - COMPREHENSIVE DEMONSTRATION")
    logger.info("="*80)
    
    demo_position_sizing()
    demo_stop_loss_take_profit()
    demo_risk_controls()
    demo_strategy_specific_config()
    demo_comprehensive_scenario()
    
    logger.info("\n" + "="*80)
    logger.info("DEMONSTRATION COMPLETE")
    logger.info("="*80)


if __name__ == '__main__':
    main()

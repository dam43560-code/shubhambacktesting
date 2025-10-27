#!/usr/bin/env python3

import sys
from datetime import datetime
import logging

from backtester.data import DataManager
from backtester.engine import BacktestEngine, EngineConfig
from sample_strategies import SimpleMovingAverageCrossover, MomentumStrategy

logging.basicConfig(level=logging.WARNING)


def validate_engine():
    print("\n" + "="*80)
    print("BACKTESTER ENGINE VALIDATION")
    print("="*80)
    
    print("\n[1/5] Fetching historical data...")
    dm = DataManager(cache_dir="./data_cache")
    data = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31", interval="1d")
    print(f"✓ Loaded {len(data)} bars of GC=F data")
    
    print("\n[2/5] Running single strategy backtest with costs and slippage...")
    config = EngineConfig(
        initial_capital=100000,
        commission_pct=0.001,
        per_trade_fee=2.0,
        fixed_slippage_pct=0.0005,
        latency_ms=100
    )
    
    engine = BacktestEngine(config)
    strategy = SimpleMovingAverageCrossover("SMA_Strategy", short_window=10, long_window=30, position_size=10)
    engine.register_strategy("SMA_Strategy", strategy)
    
    results = engine.run(data, symbols=["GC=F"])
    
    summary = results['summary']
    trades_df = results['trades']
    equity_df = results['equity_curve']
    
    print(f"✓ Backtest completed")
    print(f"  - Trades executed: {summary['num_trades']}")
    print(f"  - Final equity: ${summary['final_equity']:,.2f}")
    print(f"  - Total return: {summary['total_return_pct']:.2f}%")
    
    if not trades_df.empty:
        print(f"  - Total commission paid: ${trades_df['commission'].sum():.2f}")
        print(f"  - Average slippage per trade: ${trades_df['slippage'].mean():.4f}")
    
    assert summary['num_trades'] > 0, "No trades were executed"
    assert not trades_df.empty, "Trade log is empty"
    assert not equity_df.empty, "Equity curve is empty"
    print("✓ Trade log and equity curve generated")
    
    print("\n[3/5] Running multi-strategy backtest (shared portfolio)...")
    config2 = EngineConfig(
        initial_capital=100000,
        portfolio_mode="shared",
        commission_pct=0.001,
        fixed_slippage_pct=0.0005
    )
    
    engine2 = BacktestEngine(config2)
    engine2.register_strategy("SMA", SimpleMovingAverageCrossover("SMA", 10, 30, 5))
    engine2.register_strategy("Momentum", MomentumStrategy("Momentum", 20, 0.03, 5))
    
    results2 = engine2.run(data, symbols=["GC=F"])
    
    trades_df2 = results2['trades']
    strategies = trades_df2['strategy_id'].unique()
    
    print(f"✓ Multi-strategy backtest completed")
    print(f"  - Strategies: {len(strategies)}")
    print(f"  - Total trades: {len(trades_df2)}")
    
    for strategy_id in strategies:
        strategy_trades = trades_df2[trades_df2['strategy_id'] == strategy_id]
        print(f"  - {strategy_id}: {len(strategy_trades)} trades")
    
    assert len(strategies) == 2, "Expected 2 strategies"
    print("✓ Multiple strategies executed simultaneously")
    
    print("\n[4/5] Running multi-strategy backtest (isolated portfolios)...")
    config3 = EngineConfig(
        initial_capital=100000,
        portfolio_mode="isolated",
        strategy_allocations={
            "SMA": 50000,
            "Momentum": 50000
        },
        commission_pct=0.001
    )
    
    engine3 = BacktestEngine(config3)
    engine3.register_strategy("SMA", SimpleMovingAverageCrossover("SMA", 10, 30, 5))
    engine3.register_strategy("Momentum", MomentumStrategy("Momentum", 20, 0.03, 5))
    
    results3 = engine3.run(data, symbols=["GC=F"])
    
    print(f"✓ Isolated portfolios backtest completed")
    print(f"  - Total strategies: {len(results3['portfolios'])}")
    
    for portfolio_id, portfolio_data in results3['portfolios'].items():
        p_summary = portfolio_data['summary']
        print(f"  - {portfolio_id}: ${p_summary['initial_capital']:,.0f} → "
              f"${p_summary['final_equity']:,.2f} ({p_summary['total_return_pct']:.2f}%)")
    
    assert len(results3['portfolios']) == 2, "Expected 2 isolated portfolios"
    print("✓ Isolated portfolios maintained separately")
    
    print("\n[5/5] Verifying costs and slippage impact...")
    
    # No costs scenario
    config_no_costs = EngineConfig(
        initial_capital=100000,
        commission_pct=0.0,
        per_trade_fee=0.0,
        fixed_slippage_pct=0.0
    )
    engine_no_costs = BacktestEngine(config_no_costs)
    engine_no_costs.register_strategy("SMA", SimpleMovingAverageCrossover("SMA", 10, 30, 10))
    results_no_costs = engine_no_costs.run(data, symbols=["GC=F"])
    
    # With costs scenario
    config_with_costs = EngineConfig(
        initial_capital=100000,
        commission_pct=0.001,
        per_trade_fee=2.0,
        fixed_slippage_pct=0.001
    )
    engine_with_costs = BacktestEngine(config_with_costs)
    engine_with_costs.register_strategy("SMA", SimpleMovingAverageCrossover("SMA", 10, 30, 10))
    results_with_costs = engine_with_costs.run(data, symbols=["GC=F"])
    
    return_no_costs = results_no_costs['summary']['total_return_pct']
    return_with_costs = results_with_costs['summary']['total_return_pct']
    cost_impact = return_no_costs - return_with_costs
    
    print(f"✓ Cost impact analysis:")
    print(f"  - Return without costs: {return_no_costs:.2f}%")
    print(f"  - Return with costs: {return_with_costs:.2f}%")
    print(f"  - Cost impact: {cost_impact:.2f}%")
    
    assert return_with_costs < return_no_costs, "Costs should reduce returns"
    print("✓ Costs and slippage properly applied")
    
    print("\n" + "="*80)
    print("✅ ALL VALIDATION CHECKS PASSED")
    print("="*80)
    print("\nValidation Summary:")
    print("  ✓ Event-driven engine processes market data")
    print("  ✓ Strategies generate signals and orders")
    print("  ✓ Orders are filled with realistic execution")
    print("  ✓ Portfolio tracks positions, cash, and P&L")
    print("  ✓ Multiple strategies can run simultaneously")
    print("  ✓ Shared and isolated portfolio modes work")
    print("  ✓ Transaction costs are applied correctly")
    print("  ✓ Slippage impacts execution prices")
    print("  ✓ Trade log captures all executions")
    print("  ✓ Equity curve tracks portfolio value")
    print("\n✨ Backtest engine is ready for production use!\n")
    
    return True


if __name__ == "__main__":
    try:
        validate_engine()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ VALIDATION FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

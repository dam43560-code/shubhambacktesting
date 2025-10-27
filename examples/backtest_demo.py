#!/usr/bin/env python3

import sys
import logging
from datetime import datetime

from backtester.data import DataManager
from backtester.engine import BacktestEngine, EngineConfig
from sample_strategies import SimpleMovingAverageCrossover, MomentumStrategy, BuyAndHoldStrategy

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def print_results(results, title="Backtest Results"):
    print("\n" + "="*80)
    print(f"{title:^80}")
    print("="*80)
    
    summary = results['summary']
    print("\n📊 Portfolio Summary:")
    print(f"  Initial Capital:    ${summary['initial_capital']:,.2f}")
    print(f"  Final Equity:       ${summary['final_equity']:,.2f}")
    print(f"  Total P&L:          ${summary['total_pnl']:,.2f}")
    print(f"  Total Return:       {summary['total_return_pct']:.2f}%")
    print(f"  Realized P&L:       ${summary['realized_pnl']:,.2f}")
    print(f"  Unrealized P&L:     ${summary['unrealized_pnl']:,.2f}")
    print(f"  Number of Trades:   {summary['num_trades']}")
    
    trades_df = results['trades']
    if not trades_df.empty:
        print("\n📝 Trade History (first 10 trades):")
        print(trades_df[['timestamp', 'symbol', 'side', 'quantity', 'fill_price', 
                         'commission', 'slippage']].head(10).to_string(index=False))
        
        print("\n💰 Trade Statistics:")
        total_commission = trades_df['commission'].sum()
        total_slippage = trades_df['slippage'].sum() * trades_df['quantity']
        print(f"  Total Commissions:  ${total_commission:.2f}")
        print(f"  Total Slippage:     ${total_slippage.sum():.2f}")
    
    equity_df = results['equity_curve']
    if not equity_df.empty:
        print("\n📈 Equity Curve (first 5 and last 5 snapshots):")
        print(equity_df[['cash', 'positions_value', 'total_equity', 'total_pnl']].head(5).to_string())
        print("...")
        print(equity_df[['cash', 'positions_value', 'total_equity', 'total_pnl']].tail(5).to_string())


def run_single_strategy_backtest():
    print("\n" + "🚀 Running Single Strategy Backtest")
    
    dm = DataManager(cache_dir="./data_cache")
    data = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31", interval="1d")
    
    print(f"✓ Loaded {len(data)} bars of data for GC=F")
    
    config = EngineConfig(
        initial_capital=100000,
        portfolio_mode="shared",
        commission_pct=0.001,
        per_trade_fee=2.0,
        fixed_slippage_pct=0.0005,
        latency_ms=100,
        record_equity_frequency=1
    )
    
    engine = BacktestEngine(config)
    
    strategy = SimpleMovingAverageCrossover(
        strategy_id="SMA_10_30",
        short_window=10,
        long_window=30,
        position_size=10
    )
    
    engine.register_strategy("SMA_10_30", strategy)
    
    print("✓ Running backtest...")
    results = engine.run(data, symbols=["GC=F"])
    
    print_results(results, "Single Strategy: SMA Crossover")
    
    return results


def run_multi_strategy_shared_portfolio():
    print("\n" + "🚀 Running Multi-Strategy Backtest (Shared Portfolio)")
    
    dm = DataManager(cache_dir="./data_cache")
    data = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31", interval="1d")
    
    print(f"✓ Loaded {len(data)} bars of data for GC=F")
    
    config = EngineConfig(
        initial_capital=100000,
        portfolio_mode="shared",
        commission_pct=0.001,
        per_trade_fee=2.0,
        fixed_slippage_pct=0.0005,
        latency_ms=100,
        record_equity_frequency=1
    )
    
    engine = BacktestEngine(config)
    
    sma_strategy = SimpleMovingAverageCrossover(
        strategy_id="SMA_10_30",
        short_window=10,
        long_window=30,
        position_size=5
    )
    
    momentum_strategy = MomentumStrategy(
        strategy_id="Momentum_20",
        lookback_period=20,
        momentum_threshold=0.03,
        position_size=5
    )
    
    engine.register_strategy("SMA_10_30", sma_strategy)
    engine.register_strategy("Momentum_20", momentum_strategy)
    
    print("✓ Registered 2 strategies")
    print("✓ Running backtest...")
    
    results = engine.run(data, symbols=["GC=F"])
    
    print_results(results, "Multi-Strategy: Shared Portfolio")
    
    trades_df = results['trades']
    if not trades_df.empty:
        print("\n📊 Per-Strategy Performance:")
        for strategy_id in trades_df['strategy_id'].unique():
            strategy_trades = trades_df[trades_df['strategy_id'] == strategy_id]
            total_pnl = strategy_trades['realized_pnl'].sum()
            num_trades = len(strategy_trades)
            print(f"  {strategy_id}: {num_trades} trades, P&L: ${total_pnl:.2f}")
    
    return results


def run_multi_strategy_isolated_portfolios():
    print("\n" + "🚀 Running Multi-Strategy Backtest (Isolated Portfolios)")
    
    dm = DataManager(cache_dir="./data_cache")
    data = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31", interval="1d")
    
    print(f"✓ Loaded {len(data)} bars of data for GC=F")
    
    config = EngineConfig(
        initial_capital=100000,
        portfolio_mode="isolated",
        strategy_allocations={
            "SMA_10_30": 40000,
            "Momentum_20": 40000,
            "BuyAndHold": 20000
        },
        commission_pct=0.001,
        per_trade_fee=2.0,
        fixed_slippage_pct=0.0005,
        latency_ms=100,
        record_equity_frequency=1
    )
    
    engine = BacktestEngine(config)
    
    sma_strategy = SimpleMovingAverageCrossover(
        strategy_id="SMA_10_30",
        short_window=10,
        long_window=30,
        position_size=5
    )
    
    momentum_strategy = MomentumStrategy(
        strategy_id="Momentum_20",
        lookback_period=20,
        momentum_threshold=0.03,
        position_size=5
    )
    
    buy_hold_strategy = BuyAndHoldStrategy(
        strategy_id="BuyAndHold",
        position_size=10
    )
    
    engine.register_strategy("SMA_10_30", sma_strategy)
    engine.register_strategy("Momentum_20", momentum_strategy)
    engine.register_strategy("BuyAndHold", buy_hold_strategy)
    
    print("✓ Registered 3 strategies with isolated portfolios")
    print("✓ Running backtest...")
    
    results = engine.run(data, symbols=["GC=F"])
    
    print("\n" + "="*80)
    print("Multi-Strategy: Isolated Portfolios".center(80))
    print("="*80)
    
    print("\n📊 Overall Summary:")
    print(f"  Total Initial Capital: ${results['summary']['total_initial_capital']:,.2f}")
    print(f"  Total Final Equity:    ${results['summary']['total_equity']:,.2f}")
    print(f"  Total P&L:             ${results['summary']['total_pnl']:,.2f}")
    print(f"  Total Return:          {results['summary']['total_return_pct']:.2f}%")
    
    print("\n📊 Per-Strategy Portfolio Performance:")
    for portfolio_id, portfolio_data in results['portfolios'].items():
        summary = portfolio_data['summary']
        print(f"\n  Strategy: {portfolio_id}")
        print(f"    Initial Capital:  ${summary['initial_capital']:,.2f}")
        print(f"    Final Equity:     ${summary['final_equity']:,.2f}")
        print(f"    P&L:              ${summary['total_pnl']:,.2f}")
        print(f"    Return:           {summary['total_return_pct']:.2f}%")
        print(f"    Num Trades:       {summary['num_trades']}")
    
    return results


def run_cost_comparison():
    print("\n" + "🚀 Running Cost/Slippage Impact Comparison")
    
    dm = DataManager(cache_dir="./data_cache")
    data = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31", interval="1d")
    
    scenarios = [
        ("No Costs", {"commission_pct": 0.0, "per_trade_fee": 0.0, "fixed_slippage_pct": 0.0}),
        ("Low Costs", {"commission_pct": 0.0005, "per_trade_fee": 1.0, "fixed_slippage_pct": 0.0001}),
        ("Realistic Costs", {"commission_pct": 0.001, "per_trade_fee": 2.0, "fixed_slippage_pct": 0.0005}),
        ("High Costs", {"commission_pct": 0.002, "per_trade_fee": 5.0, "fixed_slippage_pct": 0.001})
    ]
    
    print("\n" + "="*80)
    print("Cost/Slippage Impact Comparison".center(80))
    print("="*80)
    print(f"\n{'Scenario':<20} {'Initial':<15} {'Final Equity':<15} {'P&L':<15} {'Return':<10} {'Trades':<10}")
    print("-"*80)
    
    for scenario_name, cost_params in scenarios:
        config = EngineConfig(
            initial_capital=100000,
            portfolio_mode="shared",
            **cost_params,
            record_equity_frequency=1
        )
        
        engine = BacktestEngine(config)
        
        strategy = SimpleMovingAverageCrossover(
            strategy_id="SMA_10_30",
            short_window=10,
            long_window=30,
            position_size=10
        )
        
        engine.register_strategy("SMA_10_30", strategy)
        results = engine.run(data, symbols=["GC=F"])
        
        summary = results['summary']
        print(f"{scenario_name:<20} ${summary['initial_capital']:>13,.0f} ${summary['final_equity']:>13,.2f} "
              f"${summary['total_pnl']:>13,.2f} {summary['total_return_pct']:>8.2f}% {summary['num_trades']:>8}")
    
    print("-"*80)


def main():
    print("\n" + "="*80)
    print("BACKTESTER ENGINE DEMONSTRATION".center(80))
    print("="*80)
    
    try:
        run_single_strategy_backtest()
        
        run_multi_strategy_shared_portfolio()
        
        run_multi_strategy_isolated_portfolios()
        
        run_cost_comparison()
        
        print("\n" + "="*80)
        print("✓ All demonstrations completed successfully!".center(80))
        print("="*80 + "\n")
        
    except Exception as e:
        logger.error(f"Error during backtest: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

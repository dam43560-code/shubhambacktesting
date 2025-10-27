"""
Backtest Engine - Example Main Script

This script demonstrates the complete workflow of the backtesting framework:
1. Data fetching from Yahoo Finance
2. Strategy configuration and initialization
3. Backtest engine execution
4. Performance analytics calculation
5. Visualization and report generation

Usage:
    python main.py                    # Run with default settings
    python main.py --config config.yaml   # Run with custom configuration
    python main.py --symbol AAPL --strategy MA  # Quick run with CLI args
"""

import argparse
import logging
import yaml
import sys
from datetime import datetime
from pathlib import Path
from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
init(autoreset=True)

from backtest_engine import (
    DataFetcher,
    MovingAverageCrossoverStrategy,
    MeanReversionStrategy,
    BacktestEngine,
    PerformanceAnalytics,
    Visualizer
)

# Configure logging
def setup_logging(level: str = "INFO", log_file: str = None):
    """Setup logging configuration"""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    handlers = [logging.StreamHandler(sys.stdout)]
    if log_file:
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=log_format,
        handlers=handlers
    )


def load_config(config_path: str = None) -> dict:
    """Load configuration from YAML file"""
    if config_path and Path(config_path).exists():
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    return None


def print_banner():
    """Print welcome banner"""
    banner = f"""
{Fore.CYAN}{'='*70}
{Fore.CYAN}    BACKTEST ENGINE - Algorithmic Trading Strategy Backtester
{Fore.CYAN}{'='*70}{Style.RESET_ALL}
"""
    print(banner)


def run_backtest(
    symbol: str = "AAPL",
    strategy_type: str = "MA",
    start_date: str = "2022-01-01",
    end_date: str = "2023-12-31",
    initial_capital: float = 100000.0,
    config: dict = None
):
    """
    Main backtest execution function
    
    Args:
        symbol: Stock ticker symbol
        strategy_type: Strategy type (MA, MR, RSI)
        start_date: Start date for backtesting
        end_date: End date for backtesting
        initial_capital: Initial capital for backtesting
        config: Configuration dictionary (overrides other args)
    """
    
    print_banner()
    
    # Use config if provided
    if config:
        symbol = config.get('data', {}).get('symbols', [symbol])[0]
        start_date = config.get('data', {}).get('start_date', start_date)
        end_date = config.get('data', {}).get('end_date', end_date)
        initial_capital = config.get('engine', {}).get('initial_capital', initial_capital)
        strategy_config = config.get('strategy', {})
        engine_config = config.get('engine', {})
        output_config = config.get('output', {})
    else:
        strategy_config = {'type': strategy_type}
        engine_config = {'initial_capital': initial_capital}
        output_config = {}
    
    # Step 1: Data Fetching
    print(f"\n{Fore.YELLOW}[1/5] Fetching market data...{Style.RESET_ALL}")
    print(f"      Symbol: {symbol}")
    print(f"      Period: {start_date} to {end_date}")
    
    fetcher = DataFetcher(source="yahoo")
    data = fetcher.fetch(
        symbols=[symbol],
        start_date=start_date,
        end_date=end_date
    )
    
    # Extract data for single symbol
    if isinstance(data.columns, pd.MultiIndex):
        data = data[symbol]
    
    print(f"{Fore.GREEN}      ✓ Fetched {len(data)} days of data{Style.RESET_ALL}")
    
    # Step 2: Strategy Configuration
    print(f"\n{Fore.YELLOW}[2/5] Configuring trading strategy...{Style.RESET_ALL}")
    
    if config and 'strategy' in config:
        strategy_name = strategy_config.get('type', 'MovingAverageCrossoverStrategy')
        params = strategy_config.get('parameters', {})
        
        if strategy_name == 'MovingAverageCrossoverStrategy' or strategy_config.get('type') == 'MA':
            strategy = MovingAverageCrossoverStrategy(
                short_window=params.get('short_window', 20),
                long_window=params.get('long_window', 50),
                name=strategy_config.get('name', 'MA_Crossover')
            )
        elif strategy_name == 'MeanReversionStrategy' or strategy_config.get('type') == 'MR':
            strategy = MeanReversionStrategy(
                window=params.get('window', 20),
                num_std=params.get('num_std', 2.0),
                name=strategy_config.get('name', 'Mean_Reversion')
            )
        else:
            strategy = MovingAverageCrossoverStrategy()
    else:
        # Default strategies based on CLI arg
        if strategy_type.upper() == "MA":
            strategy = MovingAverageCrossoverStrategy(
                short_window=20,
                long_window=50,
                name="MA_Crossover"
            )
        elif strategy_type.upper() == "MR":
            strategy = MeanReversionStrategy(
                window=20,
                num_std=2.0,
                name="Mean_Reversion"
            )
        else:
            strategy = MovingAverageCrossoverStrategy()
    
    print(f"      Strategy: {strategy.name}")
    print(f"      Parameters: {strategy.config}")
    print(f"{Fore.GREEN}      ✓ Strategy configured{Style.RESET_ALL}")
    
    # Step 3: Engine Execution
    print(f"\n{Fore.YELLOW}[3/5] Running backtest engine...{Style.RESET_ALL}")
    
    engine = BacktestEngine(
        initial_capital=engine_config.get('initial_capital', initial_capital),
        commission=engine_config.get('commission', 0.001),
        slippage=engine_config.get('slippage', 0.0005),
        risk_per_trade=engine_config.get('risk_per_trade', 0.02),
        max_positions=engine_config.get('max_positions', 1)
    )
    
    print(f"      Initial Capital: ${engine.initial_capital:,.2f}")
    print(f"      Commission: {engine.commission*100:.2f}%")
    print(f"      Slippage: {engine.slippage*100:.3f}%")
    
    results = engine.run(data, strategy, symbol=symbol)
    
    print(f"{Fore.GREEN}      ✓ Backtest completed{Style.RESET_ALL}")
    print(f"      Total Trades: {results['total_trades']}")
    print(f"      Final Capital: ${results['final_capital']:,.2f}")
    
    # Step 4: Performance Analytics
    print(f"\n{Fore.YELLOW}[4/5] Calculating performance analytics...{Style.RESET_ALL}")
    
    analytics = PerformanceAnalytics(results)
    metrics = analytics.calculate_metrics()
    
    print(f"{Fore.GREEN}      ✓ Analytics calculated{Style.RESET_ALL}")
    
    # Print detailed summary
    analytics.print_summary()
    
    # Export analytics
    output_dir = output_config.get('directory', 'output')
    Path(output_dir).mkdir(exist_ok=True)
    
    if output_config.get('export_metrics', True):
        analytics.export_to_csv(f"{output_dir}/metrics.csv")
        print(f"      Metrics exported to {output_dir}/metrics.csv")
    
    if output_config.get('export_trades', True):
        analytics.export_trades(f"{output_dir}/trades.csv")
        print(f"      Trades exported to {output_dir}/trades.csv")
    
    # Step 5: Visualization
    print(f"\n{Fore.YELLOW}[5/5] Generating visualizations...{Style.RESET_ALL}")
    
    visualizer = Visualizer(results, output_dir=output_dir)
    
    show_plots = output_config.get('show_plots', False)
    if output_config.get('save_plots', True):
        visualizer.create_full_report(show=show_plots)
        print(f"{Fore.GREEN}      ✓ Visualizations saved to {output_dir}/{Style.RESET_ALL}")
        print(f"        - equity_curve.png")
        print(f"        - drawdown.png")
        print(f"        - returns_distribution.png")
        print(f"        - trading_signals.png")
        print(f"        - monthly_returns.png")
    
    # Final summary
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"    BACKTEST COMPLETE")
    print(f"{'='*70}{Style.RESET_ALL}\n")
    
    return_pct = metrics['total_return_pct']
    color = Fore.GREEN if return_pct > 0 else Fore.RED
    
    print(f"Total Return: {color}{return_pct:+.2f}%{Style.RESET_ALL}")
    print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.3f}")
    print(f"Max Drawdown: {metrics['max_drawdown_pct']:.2f}%")
    print(f"Win Rate: {metrics['win_rate']*100:.2f}%\n")
    
    print(f"All results saved to: {Fore.CYAN}{output_dir}/{Style.RESET_ALL}\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Backtest Engine - Algorithmic Trading Strategy Backtester",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py
  python main.py --symbol TSLA --strategy MA
  python main.py --config config_example.yaml
  python main.py --symbol AAPL --start 2020-01-01 --end 2023-12-31
        """
    )
    
    parser.add_argument(
        '--config',
        type=str,
        help='Path to YAML configuration file'
    )
    parser.add_argument(
        '--symbol',
        type=str,
        default='AAPL',
        help='Stock ticker symbol (default: AAPL)'
    )
    parser.add_argument(
        '--strategy',
        type=str,
        choices=['MA', 'MR', 'RSI'],
        default='MA',
        help='Strategy type: MA (Moving Average), MR (Mean Reversion), RSI (default: MA)'
    )
    parser.add_argument(
        '--start',
        type=str,
        default='2022-01-01',
        help='Start date (YYYY-MM-DD) (default: 2022-01-01)'
    )
    parser.add_argument(
        '--end',
        type=str,
        default='2023-12-31',
        help='End date (YYYY-MM-DD) (default: 2023-12-31)'
    )
    parser.add_argument(
        '--capital',
        type=float,
        default=100000.0,
        help='Initial capital (default: 100000.0)'
    )
    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level (default: INFO)'
    )
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(level=args.log_level, log_file='backtest.log')
    
    # Load config if provided
    config = load_config(args.config) if args.config else None
    
    # Override logging from config
    if config and 'logging' in config:
        setup_logging(
            level=config['logging'].get('level', 'INFO'),
            log_file=config['logging'].get('file', 'backtest.log')
        )
    
    try:
        # Run backtest
        run_backtest(
            symbol=args.symbol,
            strategy_type=args.strategy,
            start_date=args.start,
            end_date=args.end,
            initial_capital=args.capital,
            config=config
        )
    except Exception as e:
        logging.error(f"Backtest failed: {e}", exc_info=True)
        print(f"\n{Fore.RED}Error: {e}{Style.RESET_ALL}\n")
        sys.exit(1)


if __name__ == "__main__":
    import pandas as pd
    main()

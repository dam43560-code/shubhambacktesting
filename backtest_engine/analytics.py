"""
Performance analytics and metrics calculation module

This module provides comprehensive performance analytics for backtesting results,
including metrics calculation, trade statistics, return aggregation, and reporting.
"""

import pandas as pd
import numpy as np
import json
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class PerformanceAnalytics:
    """
    Calculate and analyze backtest performance metrics with support for
    multi-strategy consolidation and comprehensive reporting.
    """
    
    def __init__(self, results: Dict[str, Any], strategy_name: str = "Strategy"):
        """
        Initialize analytics with backtest results
        
        Args:
            results: Dictionary containing backtest results
            strategy_name: Name of the strategy for identification
        """
        self.results = results
        self.strategy_name = strategy_name
        self.metrics = {}
        self.trade_stats = {}
        self.return_series = {}
        
    def calculate_metrics(self, risk_free_rate: float = 0.02) -> Dict[str, float]:
        """
        Calculate comprehensive performance metrics
        
        Args:
            risk_free_rate: Annual risk-free rate for Sharpe/Sortino calculations
            
        Returns:
            Dictionary of performance metrics
        """
        logger.info(f"Calculating performance metrics for {self.strategy_name}")
        
        positions = self.results['positions']
        trades = self.results.get('trades', pd.DataFrame())
        
        # Basic returns
        total_return = self.results['total_return']
        returns = positions['returns'].dropna()
        
        # Time calculations
        total_days = (positions.index[-1] - positions.index[0]).days
        years = total_days / 365.25
        
        # Calculate exposure time
        exposure_time = self._calculate_exposure_time(positions)
        
        # Calculate metrics
        self.metrics = {
            'total_return': total_return,
            'total_return_pct': total_return * 100,
            'cagr': self._calculate_cagr(positions, years),
            'cagr_pct': self._calculate_cagr(positions, years) * 100,
            'annualized_return': self._calculate_annualized_return(positions),
            'annualized_return_pct': self._calculate_annualized_return(positions) * 100,
            'sharpe_ratio': self._calculate_sharpe_ratio(returns, risk_free_rate),
            'sortino_ratio': self._calculate_sortino_ratio(returns, risk_free_rate),
            'max_drawdown': self._calculate_max_drawdown(positions['total']),
            'max_drawdown_pct': self._calculate_max_drawdown(positions['total']) * 100,
            'calmar_ratio': self._calculate_calmar_ratio(positions),
            'win_rate': self._calculate_win_rate(trades),
            'win_rate_pct': self._calculate_win_rate(trades) * 100,
            'profit_factor': self._calculate_profit_factor(trades),
            'avg_win': self._calculate_avg_win(trades),
            'avg_loss': self._calculate_avg_loss(trades),
            'avg_win_pct': self._calculate_avg_win_pct(trades),
            'avg_loss_pct': self._calculate_avg_loss_pct(trades),
            'largest_win': self._calculate_largest_win(trades),
            'largest_loss': self._calculate_largest_loss(trades),
            'total_trades': len(trades[trades['type'] == 'BUY']) if not trades.empty else 0,
            'winning_trades': self.results.get('winning_trades', 0),
            'losing_trades': self.results.get('losing_trades', 0),
            'volatility': returns.std() * np.sqrt(252),
            'volatility_pct': returns.std() * np.sqrt(252) * 100,
            'skewness': returns.skew(),
            'kurtosis': returns.kurtosis(),
            'exposure_time': exposure_time,
            'exposure_time_pct': exposure_time * 100,
            'total_days': total_days,
            'trading_period_years': years,
            'initial_capital': self.results['initial_capital'],
            'final_capital': self.results['final_capital']
        }
        
        return self.metrics
    
    def calculate_trade_statistics(self) -> Dict[str, Any]:
        """
        Calculate detailed trade-level statistics including holding periods
        
        Returns:
            Dictionary of trade statistics
        """
        logger.info(f"Calculating trade statistics for {self.strategy_name}")
        
        trades = self.results.get('trades', pd.DataFrame())
        
        if trades.empty:
            self.trade_stats = {
                'total_trades': 0,
                'holding_periods': [],
                'avg_holding_period_days': 0,
                'median_holding_period_days': 0,
                'min_holding_period_days': 0,
                'max_holding_period_days': 0
            }
            return self.trade_stats
        
        # Calculate holding periods for each trade
        holding_periods = self._calculate_holding_periods(trades)
        
        self.trade_stats = {
            'total_trades': len(trades[trades['type'] == 'BUY']),
            'holding_periods': holding_periods,
            'avg_holding_period_days': np.mean(holding_periods) if holding_periods else 0,
            'median_holding_period_days': np.median(holding_periods) if holding_periods else 0,
            'min_holding_period_days': np.min(holding_periods) if holding_periods else 0,
            'max_holding_period_days': np.max(holding_periods) if holding_periods else 0,
            'winning_holding_periods': self._get_winning_holding_periods(trades),
            'losing_holding_periods': self._get_losing_holding_periods(trades)
        }
        
        return self.trade_stats
    
    def calculate_return_series(self) -> Dict[str, pd.DataFrame]:
        """
        Generate return series with daily, monthly, and yearly aggregation
        
        Returns:
            Dictionary containing daily, monthly, and yearly return DataFrames
        """
        logger.info(f"Calculating return series aggregations for {self.strategy_name}")
        
        positions = self.results['positions']
        
        # Daily returns (already available)
        daily_returns = positions[['returns', 'total']].copy()
        daily_returns.columns = ['daily_return', 'equity']
        
        # Monthly aggregation
        monthly_returns = self._aggregate_monthly_returns(positions)
        
        # Yearly aggregation
        yearly_returns = self._aggregate_yearly_returns(positions)
        
        self.return_series = {
            'daily': daily_returns,
            'monthly': monthly_returns,
            'yearly': yearly_returns
        }
        
        return self.return_series
    
    def _calculate_cagr(self, positions: pd.DataFrame, years: float) -> float:
        """Calculate Compound Annual Growth Rate"""
        if years == 0:
            return 0.0
        
        initial_capital = self.results['initial_capital']
        final_capital = self.results['final_capital']
        
        cagr = (final_capital / initial_capital) ** (1 / years) - 1
        return cagr
    
    def _calculate_annualized_return(self, positions: pd.DataFrame) -> float:
        """Calculate annualized return"""
        total_days = (positions.index[-1] - positions.index[0]).days
        years = total_days / 365.25
        
        if years == 0:
            return 0.0
            
        total_return = self.results['total_return']
        annualized = (1 + total_return) ** (1 / years) - 1
        
        return annualized
    
    def _calculate_sharpe_ratio(
        self, 
        returns: pd.Series,
        risk_free_rate: float = 0.02
    ) -> float:
        """Calculate Sharpe ratio"""
        if returns.std() == 0:
            return 0.0
            
        excess_returns = returns - (risk_free_rate / 252)
        sharpe = np.sqrt(252) * excess_returns.mean() / returns.std()
        
        return sharpe
    
    def _calculate_sortino_ratio(
        self,
        returns: pd.Series,
        risk_free_rate: float = 0.02,
        target_return: float = 0.0
    ) -> float:
        """Calculate Sortino ratio"""
        excess_returns = returns - (risk_free_rate / 252)
        downside_returns = returns[returns < target_return]
        
        if len(downside_returns) == 0 or downside_returns.std() == 0:
            return 0.0
            
        sortino = np.sqrt(252) * excess_returns.mean() / downside_returns.std()
        
        return sortino
    
    def _calculate_max_drawdown(self, equity_curve: pd.Series) -> float:
        """Calculate maximum drawdown"""
        cumulative = equity_curve
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        
        return drawdown.min()
    
    def _calculate_calmar_ratio(self, positions: pd.DataFrame) -> float:
        """Calculate Calmar ratio"""
        annualized_return = self._calculate_annualized_return(positions)
        max_drawdown = abs(self._calculate_max_drawdown(positions['total']))
        
        if max_drawdown == 0:
            return 0.0
            
        return annualized_return / max_drawdown
    
    def _calculate_win_rate(self, trades: pd.DataFrame) -> float:
        """Calculate win rate"""
        if trades.empty:
            return 0.0
            
        closed_trades = trades[trades['type'] == 'SELL']
        if len(closed_trades) == 0:
            return 0.0
            
        winning = len(closed_trades[closed_trades['pnl'] > 0])
        
        return winning / len(closed_trades)
    
    def _calculate_profit_factor(self, trades: pd.DataFrame) -> float:
        """Calculate profit factor"""
        if trades.empty:
            return 0.0
            
        closed_trades = trades[trades['type'] == 'SELL']
        if len(closed_trades) == 0:
            return 0.0
            
        gross_profit = closed_trades[closed_trades['pnl'] > 0]['pnl'].sum()
        gross_loss = abs(closed_trades[closed_trades['pnl'] < 0]['pnl'].sum())
        
        if gross_loss == 0:
            return float('inf') if gross_profit > 0 else 0.0
            
        return gross_profit / gross_loss
    
    def _calculate_avg_win(self, trades: pd.DataFrame) -> float:
        """Calculate average winning trade"""
        if trades.empty:
            return 0.0
            
        closed_trades = trades[trades['type'] == 'SELL']
        winning_trades = closed_trades[closed_trades['pnl'] > 0]
        
        return winning_trades['pnl'].mean() if len(winning_trades) > 0 else 0.0
    
    def _calculate_avg_loss(self, trades: pd.DataFrame) -> float:
        """Calculate average losing trade"""
        if trades.empty:
            return 0.0
            
        closed_trades = trades[trades['type'] == 'SELL']
        losing_trades = closed_trades[closed_trades['pnl'] < 0]
        
        return losing_trades['pnl'].mean() if len(losing_trades) > 0 else 0.0
    
    def _calculate_avg_win_pct(self, trades: pd.DataFrame) -> float:
        """Calculate average winning trade percentage"""
        if trades.empty:
            return 0.0
            
        closed_trades = trades[trades['type'] == 'SELL']
        winning_trades = closed_trades[closed_trades['pnl'] > 0]
        
        if len(winning_trades) == 0 or 'return' not in winning_trades.columns:
            return 0.0
        
        return winning_trades['return'].mean() * 100
    
    def _calculate_avg_loss_pct(self, trades: pd.DataFrame) -> float:
        """Calculate average losing trade percentage"""
        if trades.empty:
            return 0.0
            
        closed_trades = trades[trades['type'] == 'SELL']
        losing_trades = closed_trades[closed_trades['pnl'] < 0]
        
        if len(losing_trades) == 0 or 'return' not in losing_trades.columns:
            return 0.0
        
        return losing_trades['return'].mean() * 100
    
    def _calculate_largest_win(self, trades: pd.DataFrame) -> float:
        """Calculate largest winning trade"""
        if trades.empty:
            return 0.0
            
        closed_trades = trades[trades['type'] == 'SELL']
        winning_trades = closed_trades[closed_trades['pnl'] > 0]
        
        return winning_trades['pnl'].max() if len(winning_trades) > 0 else 0.0
    
    def _calculate_largest_loss(self, trades: pd.DataFrame) -> float:
        """Calculate largest losing trade"""
        if trades.empty:
            return 0.0
            
        closed_trades = trades[trades['type'] == 'SELL']
        losing_trades = closed_trades[closed_trades['pnl'] < 0]
        
        return losing_trades['pnl'].min() if len(losing_trades) > 0 else 0.0
    
    def _calculate_exposure_time(self, positions: pd.DataFrame) -> float:
        """
        Calculate the fraction of time that the strategy was exposed to the market
        (i.e., had open positions)
        """
        if 'holdings' not in positions.columns:
            return 0.0
        
        # Count days with positions
        days_with_position = (positions['holdings'] > 0).sum()
        total_days = len(positions)
        
        if total_days == 0:
            return 0.0
        
        return days_with_position / total_days
    
    def _calculate_holding_periods(self, trades: pd.DataFrame) -> List[float]:
        """
        Calculate holding periods for each completed trade
        
        Returns:
            List of holding periods in days
        """
        if trades.empty:
            return []
        
        holding_periods = []
        buy_trades = trades[trades['type'] == 'BUY']
        sell_trades = trades[trades['type'] == 'SELL']
        
        # Match buys with sells
        for i in range(min(len(buy_trades), len(sell_trades))):
            buy_date = buy_trades.iloc[i]['date']
            sell_date = sell_trades.iloc[i]['date']
            holding_period = (sell_date - buy_date).days
            holding_periods.append(holding_period)
        
        return holding_periods
    
    def _get_winning_holding_periods(self, trades: pd.DataFrame) -> List[float]:
        """Get holding periods for winning trades only"""
        if trades.empty:
            return []
        
        holding_periods = []
        buy_trades = trades[trades['type'] == 'BUY']
        sell_trades = trades[trades['type'] == 'SELL']
        
        for i in range(min(len(buy_trades), len(sell_trades))):
            if sell_trades.iloc[i]['pnl'] > 0:
                buy_date = buy_trades.iloc[i]['date']
                sell_date = sell_trades.iloc[i]['date']
                holding_period = (sell_date - buy_date).days
                holding_periods.append(holding_period)
        
        return holding_periods
    
    def _get_losing_holding_periods(self, trades: pd.DataFrame) -> List[float]:
        """Get holding periods for losing trades only"""
        if trades.empty:
            return []
        
        holding_periods = []
        buy_trades = trades[trades['type'] == 'BUY']
        sell_trades = trades[trades['type'] == 'SELL']
        
        for i in range(min(len(buy_trades), len(sell_trades))):
            if sell_trades.iloc[i]['pnl'] < 0:
                buy_date = buy_trades.iloc[i]['date']
                sell_date = sell_trades.iloc[i]['date']
                holding_period = (sell_date - buy_date).days
                holding_periods.append(holding_period)
        
        return holding_periods
    
    def _aggregate_monthly_returns(self, positions: pd.DataFrame) -> pd.DataFrame:
        """Aggregate returns to monthly frequency"""
        monthly_equity = positions['total'].resample('ME').last()
        monthly_returns = monthly_equity.pct_change()
        
        monthly_df = pd.DataFrame({
            'period': monthly_equity.index.strftime('%Y-%m'),
            'return': monthly_returns.values,
            'return_pct': monthly_returns.values * 100,
            'equity': monthly_equity.values
        }, index=monthly_equity.index)
        
        return monthly_df
    
    def _aggregate_yearly_returns(self, positions: pd.DataFrame) -> pd.DataFrame:
        """Aggregate returns to yearly frequency"""
        yearly_equity = positions['total'].resample('YE').last()
        yearly_returns = yearly_equity.pct_change()
        
        yearly_df = pd.DataFrame({
            'period': yearly_equity.index.strftime('%Y'),
            'return': yearly_returns.values,
            'return_pct': yearly_returns.values * 100,
            'equity': yearly_equity.values
        }, index=yearly_equity.index)
        
        return yearly_df
    
    def print_summary(self):
        """Print a formatted summary of metrics"""
        if not self.metrics:
            self.calculate_metrics()
        
        if not self.trade_stats:
            self.calculate_trade_statistics()
        
        print("\n" + "="*70)
        print(f"BACKTEST PERFORMANCE SUMMARY - {self.strategy_name}")
        print("="*70)
        
        print(f"\nStrategy: {self.results.get('strategy', self.strategy_name)}")
        print(f"Symbol: {self.results.get('symbol', 'N/A')}")
        print(f"Initial Capital: ${self.results['initial_capital']:,.2f}")
        print(f"Final Capital: ${self.results['final_capital']:,.2f}")
        print(f"Trading Period: {self.metrics['trading_period_years']:.2f} years ({self.metrics['total_days']} days)")
        
        print("\n" + "-"*70)
        print("RETURNS")
        print("-"*70)
        print(f"Total Return: {self.metrics['total_return_pct']:.2f}%")
        print(f"CAGR: {self.metrics['cagr_pct']:.2f}%")
        print(f"Annualized Return: {self.metrics['annualized_return_pct']:.2f}%")
        
        print("\n" + "-"*70)
        print("RISK METRICS")
        print("-"*70)
        print(f"Sharpe Ratio: {self.metrics['sharpe_ratio']:.3f}")
        print(f"Sortino Ratio: {self.metrics['sortino_ratio']:.3f}")
        print(f"Max Drawdown: {self.metrics['max_drawdown_pct']:.2f}%")
        print(f"Calmar Ratio: {self.metrics['calmar_ratio']:.3f}")
        print(f"Volatility (Annualized): {self.metrics['volatility_pct']:.2f}%")
        
        print("\n" + "-"*70)
        print("TRADE STATISTICS")
        print("-"*70)
        print(f"Total Trades: {self.metrics['total_trades']}")
        print(f"Winning Trades: {self.metrics['winning_trades']}")
        print(f"Losing Trades: {self.metrics['losing_trades']}")
        print(f"Win Rate: {self.metrics['win_rate_pct']:.2f}%")
        print(f"Profit Factor: {self.metrics['profit_factor']:.3f}")
        print(f"Average Win: ${self.metrics['avg_win']:.2f}")
        print(f"Average Loss: ${self.metrics['avg_loss']:.2f}")
        print(f"Largest Win: ${self.metrics['largest_win']:.2f}")
        print(f"Largest Loss: ${self.metrics['largest_loss']:.2f}")
        
        print("\n" + "-"*70)
        print("HOLDING PERIODS")
        print("-"*70)
        print(f"Average Holding Period: {self.trade_stats['avg_holding_period_days']:.1f} days")
        print(f"Median Holding Period: {self.trade_stats['median_holding_period_days']:.1f} days")
        print(f"Min Holding Period: {self.trade_stats['min_holding_period_days']:.1f} days")
        print(f"Max Holding Period: {self.trade_stats['max_holding_period_days']:.1f} days")
        
        print("\n" + "-"*70)
        print("EXPOSURE")
        print("-"*70)
        print(f"Exposure Time: {self.metrics['exposure_time_pct']:.2f}%")
        
        print("\n" + "="*70 + "\n")
    
    def export_to_csv(self, filepath: str):
        """
        Export metrics to CSV file
        
        Args:
            filepath: Path to output CSV file
        """
        if not self.metrics:
            self.calculate_metrics()
            
        df = pd.DataFrame([self.metrics])
        df.insert(0, 'strategy', self.strategy_name)
        df.to_csv(filepath, index=False)
        logger.info(f"Metrics exported to {filepath}")
    
    def export_to_json(self, filepath: str):
        """
        Export metrics to JSON file
        
        Args:
            filepath: Path to output JSON file
        """
        if not self.metrics:
            self.calculate_metrics()
        
        output = {
            'strategy': self.strategy_name,
            'metrics': self.metrics,
            'generated_at': datetime.now().isoformat()
        }
        
        with open(filepath, 'w') as f:
            json.dump(output, f, indent=2, default=str)
        
        logger.info(f"Metrics exported to {filepath}")
    
    def export_trades(self, filepath: str, format: str = 'csv'):
        """
        Export trade history to file
        
        Args:
            filepath: Path to output file
            format: Export format ('csv' or 'json')
        """
        trades = self.results.get('trades', pd.DataFrame())
        
        if trades.empty:
            logger.warning("No trades to export")
            return
        
        if format.lower() == 'csv':
            trades.to_csv(filepath, index=False)
            logger.info(f"Trades exported to {filepath}")
        elif format.lower() == 'json':
            trades_dict = trades.to_dict(orient='records')
            output = {
                'strategy': self.strategy_name,
                'trades': trades_dict,
                'generated_at': datetime.now().isoformat()
            }
            with open(filepath, 'w') as f:
                json.dump(output, f, indent=2, default=str)
            logger.info(f"Trades exported to {filepath}")
    
    def export_return_series(self, output_dir: str):
        """
        Export return series (daily, monthly, yearly) to CSV files
        
        Args:
            output_dir: Directory to save return series files
        """
        if not self.return_series:
            self.calculate_return_series()
        
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Export each timeframe
        for timeframe, df in self.return_series.items():
            filepath = os.path.join(output_dir, f'returns_{timeframe}.csv')
            df.to_csv(filepath)
            logger.info(f"{timeframe.capitalize()} returns exported to {filepath}")
    
    def get_metrics(self) -> Dict[str, float]:
        """Get calculated metrics"""
        if not self.metrics:
            self.calculate_metrics()
        return self.metrics
    
    def get_trade_statistics(self) -> Dict[str, Any]:
        """Get trade statistics"""
        if not self.trade_stats:
            self.calculate_trade_statistics()
        return self.trade_stats
    
    def get_return_series(self) -> Dict[str, pd.DataFrame]:
        """Get return series"""
        if not self.return_series:
            self.calculate_return_series()
        return self.return_series


class MultiStrategyAnalytics:
    """
    Analytics for multiple strategies with consolidation and comparison capabilities
    """
    
    def __init__(self):
        """Initialize multi-strategy analytics"""
        self.strategies = {}
        self.consolidated_metrics = {}
    
    def add_strategy(self, strategy_name: str, analytics: PerformanceAnalytics):
        """
        Add a strategy's analytics for comparison
        
        Args:
            strategy_name: Name of the strategy
            analytics: PerformanceAnalytics instance for the strategy
        """
        self.strategies[strategy_name] = analytics
        logger.info(f"Added strategy '{strategy_name}' to multi-strategy analytics")
    
    def consolidate_metrics(self) -> pd.DataFrame:
        """
        Consolidate metrics from all strategies into a single DataFrame
        
        Returns:
            DataFrame with metrics from all strategies
        """
        metrics_list = []
        
        for name, analytics in self.strategies.items():
            metrics = analytics.get_metrics()
            metrics['strategy_name'] = name
            metrics_list.append(metrics)
        
        consolidated_df = pd.DataFrame(metrics_list)
        
        # Reorder columns to have strategy_name first
        cols = ['strategy_name'] + [col for col in consolidated_df.columns if col != 'strategy_name']
        consolidated_df = consolidated_df[cols]
        
        self.consolidated_metrics = consolidated_df
        return consolidated_df
    
    def compare_strategies(self) -> pd.DataFrame:
        """
        Compare key metrics across all strategies
        
        Returns:
            DataFrame comparing key metrics
        """
        if self.consolidated_metrics is None or len(self.consolidated_metrics) == 0:
            self.consolidate_metrics()
        
        # Select key comparison metrics
        comparison_cols = [
            'strategy_name',
            'total_return_pct',
            'cagr_pct',
            'sharpe_ratio',
            'sortino_ratio',
            'max_drawdown_pct',
            'win_rate_pct',
            'profit_factor',
            'volatility_pct',
            'exposure_time_pct'
        ]
        
        available_cols = [col for col in comparison_cols if col in self.consolidated_metrics.columns]
        comparison_df = self.consolidated_metrics[available_cols].copy()
        
        return comparison_df
    
    def export_consolidated_metrics(self, filepath: str, format: str = 'csv'):
        """
        Export consolidated metrics for all strategies
        
        Args:
            filepath: Path to output file
            format: Export format ('csv' or 'json')
        """
        if self.consolidated_metrics is None or len(self.consolidated_metrics) == 0:
            self.consolidate_metrics()
        
        if format.lower() == 'csv':
            self.consolidated_metrics.to_csv(filepath, index=False)
            logger.info(f"Consolidated metrics exported to {filepath}")
        elif format.lower() == 'json':
            output = {
                'strategies': self.consolidated_metrics.to_dict(orient='records'),
                'generated_at': datetime.now().isoformat()
            }
            with open(filepath, 'w') as f:
                json.dump(output, f, indent=2, default=str)
            logger.info(f"Consolidated metrics exported to {filepath}")
    
    def export_comparison(self, filepath: str):
        """
        Export strategy comparison to CSV
        
        Args:
            filepath: Path to output CSV file
        """
        comparison_df = self.compare_strategies()
        comparison_df.to_csv(filepath, index=False)
        logger.info(f"Strategy comparison exported to {filepath}")
    
    def print_comparison(self):
        """Print a formatted comparison of all strategies"""
        comparison_df = self.compare_strategies()
        
        print("\n" + "="*100)
        print("MULTI-STRATEGY COMPARISON")
        print("="*100 + "\n")
        
        print(comparison_df.to_string(index=False))
        print("\n" + "="*100 + "\n")
    
    def get_best_strategy(self, metric: str = 'sharpe_ratio') -> Tuple[str, float]:
        """
        Get the best performing strategy based on a specific metric
        
        Args:
            metric: Metric to use for comparison
            
        Returns:
            Tuple of (strategy_name, metric_value)
        """
        if self.consolidated_metrics is None or len(self.consolidated_metrics) == 0:
            self.consolidate_metrics()
        
        if metric not in self.consolidated_metrics.columns:
            raise ValueError(f"Metric '{metric}' not found in consolidated metrics")
        
        # For metrics like drawdown (negative is better), we want minimum
        if 'drawdown' in metric.lower():
            idx = self.consolidated_metrics[metric].idxmin()
        else:
            idx = self.consolidated_metrics[metric].idxmax()
        
        best_strategy = self.consolidated_metrics.loc[idx, 'strategy_name']
        best_value = self.consolidated_metrics.loc[idx, metric]
        
        return best_strategy, best_value

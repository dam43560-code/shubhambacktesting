"""
Performance analytics and metrics calculation
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class PerformanceAnalytics:
    """
    Calculate and analyze backtest performance metrics
    """
    
    def __init__(self, results: Dict[str, Any]):
        """
        Initialize analytics with backtest results
        
        Args:
            results: Dictionary containing backtest results
        """
        self.results = results
        self.metrics = {}
        
    def calculate_metrics(self) -> Dict[str, float]:
        """
        Calculate comprehensive performance metrics
        
        Returns:
            Dictionary of performance metrics
        """
        logger.info("Calculating performance metrics")
        
        positions = self.results['positions']
        trades = self.results.get('trades', pd.DataFrame())
        
        # Basic returns
        total_return = self.results['total_return']
        returns = positions['returns'].dropna()
        
        # Calculate metrics
        self.metrics = {
            'total_return': total_return,
            'total_return_pct': total_return * 100,
            'annualized_return': self._calculate_annualized_return(positions),
            'sharpe_ratio': self._calculate_sharpe_ratio(returns),
            'sortino_ratio': self._calculate_sortino_ratio(returns),
            'max_drawdown': self._calculate_max_drawdown(positions['total']),
            'max_drawdown_pct': self._calculate_max_drawdown(positions['total']) * 100,
            'calmar_ratio': self._calculate_calmar_ratio(positions),
            'win_rate': self._calculate_win_rate(trades),
            'profit_factor': self._calculate_profit_factor(trades),
            'avg_win': self._calculate_avg_win(trades),
            'avg_loss': self._calculate_avg_loss(trades),
            'largest_win': self._calculate_largest_win(trades),
            'largest_loss': self._calculate_largest_loss(trades),
            'total_trades': len(trades[trades['type'] == 'BUY']) if not trades.empty else 0,
            'winning_trades': self.results.get('winning_trades', 0),
            'losing_trades': self.results.get('losing_trades', 0),
            'volatility': returns.std() * np.sqrt(252),
            'skewness': returns.skew(),
            'kurtosis': returns.kurtosis()
        }
        
        return self.metrics
    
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
    
    def print_summary(self):
        """Print a formatted summary of metrics"""
        if not self.metrics:
            self.calculate_metrics()
        
        print("\n" + "="*60)
        print("BACKTEST PERFORMANCE SUMMARY")
        print("="*60)
        
        print(f"\nStrategy: {self.results['strategy']}")
        print(f"Symbol: {self.results['symbol']}")
        print(f"Initial Capital: ${self.results['initial_capital']:,.2f}")
        print(f"Final Capital: ${self.results['final_capital']:,.2f}")
        
        print("\n" + "-"*60)
        print("RETURNS")
        print("-"*60)
        print(f"Total Return: {self.metrics['total_return_pct']:.2f}%")
        print(f"Annualized Return: {self.metrics['annualized_return']*100:.2f}%")
        
        print("\n" + "-"*60)
        print("RISK METRICS")
        print("-"*60)
        print(f"Sharpe Ratio: {self.metrics['sharpe_ratio']:.3f}")
        print(f"Sortino Ratio: {self.metrics['sortino_ratio']:.3f}")
        print(f"Max Drawdown: {self.metrics['max_drawdown_pct']:.2f}%")
        print(f"Calmar Ratio: {self.metrics['calmar_ratio']:.3f}")
        print(f"Volatility: {self.metrics['volatility']*100:.2f}%")
        
        print("\n" + "-"*60)
        print("TRADE STATISTICS")
        print("-"*60)
        print(f"Total Trades: {self.metrics['total_trades']}")
        print(f"Winning Trades: {self.metrics['winning_trades']}")
        print(f"Losing Trades: {self.metrics['losing_trades']}")
        print(f"Win Rate: {self.metrics['win_rate']*100:.2f}%")
        print(f"Profit Factor: {self.metrics['profit_factor']:.3f}")
        print(f"Average Win: ${self.metrics['avg_win']:.2f}")
        print(f"Average Loss: ${self.metrics['avg_loss']:.2f}")
        print(f"Largest Win: ${self.metrics['largest_win']:.2f}")
        print(f"Largest Loss: ${self.metrics['largest_loss']:.2f}")
        
        print("\n" + "="*60 + "\n")
    
    def export_to_csv(self, filepath: str):
        """Export metrics to CSV file"""
        if not self.metrics:
            self.calculate_metrics()
            
        df = pd.DataFrame([self.metrics])
        df.to_csv(filepath, index=False)
        logger.info(f"Metrics exported to {filepath}")
    
    def export_trades(self, filepath: str):
        """Export trade history to CSV file"""
        trades = self.results.get('trades', pd.DataFrame())
        if not trades.empty:
            trades.to_csv(filepath, index=False)
            logger.info(f"Trades exported to {filepath}")
    
    def get_metrics(self) -> Dict[str, float]:
        """Get calculated metrics"""
        if not self.metrics:
            self.calculate_metrics()
        return self.metrics

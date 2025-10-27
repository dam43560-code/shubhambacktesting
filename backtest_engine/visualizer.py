"""
Visualization module for creating charts and plots
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, Optional
import logging
import os

logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)


class Visualizer:
    """
    Creates visualizations for backtest results
    """
    
    def __init__(self, results: Dict[str, Any], output_dir: str = "output"):
        """
        Initialize visualizer
        
        Args:
            results: Backtest results dictionary
            output_dir: Directory to save plots
        """
        self.results = results
        self.output_dir = output_dir
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
    def plot_equity_curve(self, save: bool = True, show: bool = False):
        """Plot portfolio equity curve over time"""
        logger.info("Plotting equity curve")
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        positions = self.results['positions']
        equity = positions['total']
        
        ax.plot(equity.index, equity.values, linewidth=2, label='Portfolio Value')
        ax.axhline(
            y=self.results['initial_capital'], 
            color='red', 
            linestyle='--', 
            alpha=0.5,
            label='Initial Capital'
        )
        
        ax.set_title(f'Equity Curve - {self.results["strategy"]}', fontsize=16, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Portfolio Value ($)', fontsize=12)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save:
            filepath = os.path.join(self.output_dir, 'equity_curve.png')
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"Equity curve saved to {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_drawdown(self, save: bool = True, show: bool = False):
        """Plot drawdown over time"""
        logger.info("Plotting drawdown")
        
        fig, ax = plt.subplots(figsize=(14, 7))
        
        positions = self.results['positions']
        equity = positions['total']
        
        # Calculate drawdown
        cumulative = equity
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        
        ax.fill_between(
            drawdown.index,
            drawdown.values * 100,
            0,
            color='red',
            alpha=0.3
        )
        ax.plot(drawdown.index, drawdown.values * 100, color='red', linewidth=2)
        
        ax.set_title(f'Drawdown - {self.results["strategy"]}', fontsize=16, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Drawdown (%)', fontsize=12)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save:
            filepath = os.path.join(self.output_dir, 'drawdown.png')
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"Drawdown plot saved to {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_returns_distribution(self, save: bool = True, show: bool = False):
        """Plot distribution of returns"""
        logger.info("Plotting returns distribution")
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        positions = self.results['positions']
        returns = positions['returns'].dropna()
        
        # Histogram
        ax1.hist(returns * 100, bins=50, alpha=0.7, edgecolor='black')
        ax1.axvline(
            x=returns.mean() * 100,
            color='red',
            linestyle='--',
            linewidth=2,
            label=f'Mean: {returns.mean()*100:.3f}%'
        )
        ax1.set_title('Returns Distribution', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Returns (%)', fontsize=12)
        ax1.set_ylabel('Frequency', fontsize=12)
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Q-Q plot
        from scipy import stats
        stats.probplot(returns, dist="norm", plot=ax2)
        ax2.set_title('Q-Q Plot', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save:
            filepath = os.path.join(self.output_dir, 'returns_distribution.png')
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"Returns distribution saved to {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_signals(self, save: bool = True, show: bool = False):
        """Plot price with buy/sell signals"""
        logger.info("Plotting trading signals")
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        data = self.results['data']
        signals = self.results['signals']
        trades = self.results.get('trades', pd.DataFrame())
        
        # Plot price
        ax.plot(data.index, data['Close'], linewidth=2, label='Close Price', alpha=0.7)
        
        # Plot moving averages if available
        if 'short_ma' in signals.columns:
            ax.plot(
                signals.index,
                signals['short_ma'],
                linewidth=1.5,
                label='Short MA',
                alpha=0.7
            )
        if 'long_ma' in signals.columns:
            ax.plot(
                signals.index,
                signals['long_ma'],
                linewidth=1.5,
                label='Long MA',
                alpha=0.7
            )
        
        # Plot buy/sell signals
        if not trades.empty:
            buy_trades = trades[trades['type'] == 'BUY']
            sell_trades = trades[trades['type'] == 'SELL']
            
            ax.scatter(
                buy_trades['date'],
                buy_trades['price'],
                marker='^',
                color='green',
                s=100,
                label='Buy Signal',
                zorder=5
            )
            ax.scatter(
                sell_trades['date'],
                sell_trades['price'],
                marker='v',
                color='red',
                s=100,
                label='Sell Signal',
                zorder=5
            )
        
        ax.set_title(
            f'Trading Signals - {self.results["strategy"]}',
            fontsize=16,
            fontweight='bold'
        )
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Price ($)', fontsize=12)
        ax.legend(loc='best', fontsize=10)
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save:
            filepath = os.path.join(self.output_dir, 'trading_signals.png')
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"Trading signals plot saved to {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_monthly_returns(self, save: bool = True, show: bool = False):
        """Plot monthly returns heatmap"""
        logger.info("Plotting monthly returns")
        
        positions = self.results['positions']
        returns = positions['returns'].dropna()
        
        # Calculate monthly returns
        monthly_returns = returns.resample('ME').apply(lambda x: (1 + x).prod() - 1)
        
        if len(monthly_returns) < 2:
            logger.warning("Not enough data for monthly returns plot")
            return
        
        # Create pivot table for heatmap
        monthly_returns.index = pd.to_datetime(monthly_returns.index)
        df = pd.DataFrame({
            'Year': monthly_returns.index.year,
            'Month': monthly_returns.index.month,
            'Return': monthly_returns.values * 100
        })
        
        pivot = df.pivot(index='Month', columns='Year', values='Return')
        
        fig, ax = plt.subplots(figsize=(14, 8))
        
        sns.heatmap(
            pivot,
            annot=True,
            fmt='.2f',
            cmap='RdYlGn',
            center=0,
            cbar_kws={'label': 'Return (%)'},
            ax=ax
        )
        
        ax.set_title(
            f'Monthly Returns Heatmap - {self.results["strategy"]}',
            fontsize=16,
            fontweight='bold'
        )
        ax.set_xlabel('Year', fontsize=12)
        ax.set_ylabel('Month', fontsize=12)
        
        # Set month labels - only for months that exist in data
        month_labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        actual_months = pivot.index.tolist()
        labels_for_actual = [month_labels[m-1] for m in actual_months]
        ax.set_yticklabels(labels_for_actual, rotation=0)
        
        plt.tight_layout()
        
        if save:
            filepath = os.path.join(self.output_dir, 'monthly_returns.png')
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            logger.info(f"Monthly returns plot saved to {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def create_full_report(self, show: bool = False):
        """Create all plots and save them"""
        logger.info("Creating full visualization report")
        
        self.plot_equity_curve(save=True, show=show)
        self.plot_drawdown(save=True, show=show)
        self.plot_returns_distribution(save=True, show=show)
        self.plot_signals(save=True, show=show)
        self.plot_monthly_returns(save=True, show=show)
        
        logger.info(f"All plots saved to {self.output_dir}/")

"""
Plotting utilities for trading strategy visualization.

This module provides functions for creating various types of financial plots
including equity curves, drawdown charts, monthly returns heatmaps, and
price charts with trade markers.
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional, Union, List, Tuple, Dict
import warnings

from .styles import get_theme


def plot_equity_curve(
    equity_data: Union[pd.Series, pd.DataFrame, np.ndarray],
    dates: Optional[Union[pd.DatetimeIndex, np.ndarray, List]] = None,
    benchmark: Optional[Union[pd.Series, np.ndarray]] = None,
    title: str = "Equity Curve",
    theme: str = "default",
    figsize: Optional[Tuple[int, int]] = None,
    save_path: Optional[str] = None,
    dpi: int = 100,
) -> plt.Figure:
    """
    Plot equity curve showing portfolio value over time.
    
    Parameters
    ----------
    equity_data : pd.Series, pd.DataFrame, or np.ndarray
        Equity values over time. If DataFrame, uses first column.
    dates : pd.DatetimeIndex, np.ndarray, or list, optional
        Date indices for x-axis. If None, uses integer indices.
    benchmark : pd.Series or np.ndarray, optional
        Benchmark equity curve to overlay for comparison.
    title : str, optional
        Plot title. Default is "Equity Curve".
    theme : str, optional
        Color theme. Options: 'default', 'dark', 'light', 'colorblind'.
    figsize : tuple, optional
        Figure size (width, height). If None, uses theme default.
    save_path : str, optional
        Path to save the figure. If None, figure is not saved.
    dpi : int, optional
        Resolution for saved figure. Default is 100.
    
    Returns
    -------
    plt.Figure
        The matplotlib figure object.
    """
    theme_config = get_theme(theme)
    
    if figsize is None:
        figsize = theme_config['figsize']
    
    plt.style.use(theme_config['style'])
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    
    # Handle different input types
    if isinstance(equity_data, pd.DataFrame):
        equity_values = equity_data.iloc[:, 0].values
        if dates is None and hasattr(equity_data, 'index'):
            dates = equity_data.index
    elif isinstance(equity_data, pd.Series):
        equity_values = equity_data.values
        if dates is None and hasattr(equity_data, 'index'):
            dates = equity_data.index
    else:
        equity_values = np.asarray(equity_data)
    
    # Handle varying data lengths
    if len(equity_values) == 0:
        warnings.warn("Empty equity data provided")
        ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                transform=ax.transAxes, fontsize=14)
        ax.set_title(title)
        if save_path:
            fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
        return fig
    
    # Create x-axis
    if dates is None:
        x_values = np.arange(len(equity_values))
    else:
        x_values = dates
    
    # Plot main equity curve
    ax.plot(x_values, equity_values, 
            color=theme_config['colors']['equity'],
            linewidth=2, label='Strategy', alpha=0.9)
    
    # Plot benchmark if provided
    if benchmark is not None:
        benchmark_values = np.asarray(benchmark) if not isinstance(benchmark, (pd.Series, np.ndarray)) else benchmark
        if len(benchmark_values) == len(equity_values):
            ax.plot(x_values, benchmark_values,
                   color=theme_config['colors']['indicator'],
                   linewidth=1.5, label='Benchmark', alpha=0.7, linestyle='--')
        else:
            warnings.warn("Benchmark length doesn't match equity data length")
    
    # Fill area under curve
    ax.fill_between(x_values, equity_values, alpha=0.2,
                    color=theme_config['colors']['equity'])
    
    # Formatting
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Date' if dates is not None else 'Time Period', fontsize=11)
    ax.set_ylabel('Portfolio Value', fontsize=11)
    ax.grid(True, alpha=0.3)
    
    if dates is not None and isinstance(x_values[0], (datetime, pd.Timestamp)):
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        fig.autofmt_xdate()
    
    if benchmark is not None:
        ax.legend(loc='best', framealpha=0.9)
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
    
    return fig


def plot_drawdown(
    equity_data: Union[pd.Series, pd.DataFrame, np.ndarray],
    dates: Optional[Union[pd.DatetimeIndex, np.ndarray, List]] = None,
    title: str = "Drawdown Chart",
    theme: str = "default",
    figsize: Optional[Tuple[int, int]] = None,
    save_path: Optional[str] = None,
    dpi: int = 100,
) -> plt.Figure:
    """
    Plot drawdown chart showing percentage decline from peak.
    
    Parameters
    ----------
    equity_data : pd.Series, pd.DataFrame, or np.ndarray
        Equity values over time. If DataFrame, uses first column.
    dates : pd.DatetimeIndex, np.ndarray, or list, optional
        Date indices for x-axis. If None, uses integer indices.
    title : str, optional
        Plot title. Default is "Drawdown Chart".
    theme : str, optional
        Color theme. Options: 'default', 'dark', 'light', 'colorblind'.
    figsize : tuple, optional
        Figure size (width, height). If None, uses theme default.
    save_path : str, optional
        Path to save the figure. If None, figure is not saved.
    dpi : int, optional
        Resolution for saved figure. Default is 100.
    
    Returns
    -------
    plt.Figure
        The matplotlib figure object.
    """
    theme_config = get_theme(theme)
    
    if figsize is None:
        figsize = theme_config['figsize']
    
    plt.style.use(theme_config['style'])
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    
    # Handle different input types
    if isinstance(equity_data, pd.DataFrame):
        equity_values = equity_data.iloc[:, 0].values
        if dates is None and hasattr(equity_data, 'index'):
            dates = equity_data.index
    elif isinstance(equity_data, pd.Series):
        equity_values = equity_data.values
        if dates is None and hasattr(equity_data, 'index'):
            dates = equity_data.index
    else:
        equity_values = np.asarray(equity_data)
    
    # Handle varying data lengths
    if len(equity_values) == 0:
        warnings.warn("Empty equity data provided")
        ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                transform=ax.transAxes, fontsize=14)
        ax.set_title(title)
        if save_path:
            fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
        return fig
    
    # Calculate drawdown
    running_max = np.maximum.accumulate(equity_values)
    drawdown = (equity_values - running_max) / running_max * 100
    
    # Create x-axis
    if dates is None:
        x_values = np.arange(len(equity_values))
    else:
        x_values = dates
    
    # Plot drawdown
    ax.fill_between(x_values, drawdown, 0,
                    color=theme_config['colors']['drawdown'],
                    alpha=0.6, label='Drawdown')
    ax.plot(x_values, drawdown,
            color=theme_config['colors']['drawdown'],
            linewidth=1.5, alpha=0.9)
    
    # Add horizontal line at zero
    ax.axhline(y=0, color='gray', linestyle='-', linewidth=1, alpha=0.5)
    
    # Formatting
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Date' if dates is not None else 'Time Period', fontsize=11)
    ax.set_ylabel('Drawdown (%)', fontsize=11)
    ax.grid(True, alpha=0.3)
    
    if dates is not None and len(x_values) > 0 and isinstance(x_values[0], (datetime, pd.Timestamp)):
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        fig.autofmt_xdate()
    
    # Add max drawdown annotation
    max_dd_idx = np.argmin(drawdown)
    max_dd_value = drawdown[max_dd_idx]
    ax.annotate(f'Max DD: {max_dd_value:.2f}%',
                xy=(x_values[max_dd_idx], max_dd_value),
                xytext=(10, 10), textcoords='offset points',
                bbox=dict(boxstyle='round,pad=0.5', fc='yellow', alpha=0.7),
                arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0'))
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
    
    return fig


def plot_monthly_returns_heatmap(
    returns_data: Union[pd.Series, pd.DataFrame, np.ndarray],
    dates: Optional[Union[pd.DatetimeIndex, np.ndarray, List]] = None,
    title: str = "Monthly Returns Heatmap",
    theme: str = "default",
    figsize: Optional[Tuple[int, int]] = None,
    save_path: Optional[str] = None,
    dpi: int = 100,
) -> plt.Figure:
    """
    Plot monthly returns as a heatmap.
    
    Parameters
    ----------
    returns_data : pd.Series, pd.DataFrame, or np.ndarray
        Returns data (can be daily returns). If DataFrame, uses first column.
    dates : pd.DatetimeIndex, np.ndarray, or list, optional
        Date indices. Required if returns_data is not a pandas object with dates.
    title : str, optional
        Plot title. Default is "Monthly Returns Heatmap".
    theme : str, optional
        Color theme. Options: 'default', 'dark', 'light', 'colorblind'.
    figsize : tuple, optional
        Figure size (width, height). If None, uses (14, 8).
    save_path : str, optional
        Path to save the figure. If None, figure is not saved.
    dpi : int, optional
        Resolution for saved figure. Default is 100.
    
    Returns
    -------
    plt.Figure
        The matplotlib figure object.
    """
    theme_config = get_theme(theme)
    
    if figsize is None:
        figsize = (14, 8)
    
    plt.style.use(theme_config['style'])
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    
    # Handle different input types
    if isinstance(returns_data, pd.DataFrame):
        returns_series = returns_data.iloc[:, 0]
    elif isinstance(returns_data, pd.Series):
        returns_series = returns_data
    else:
        returns_array = np.asarray(returns_data)
        if dates is None:
            warnings.warn("Dates required for monthly returns heatmap. Using sequential indices.")
            dates = pd.date_range(start='2020-01-01', periods=len(returns_array), freq='D')
        returns_series = pd.Series(returns_array, index=pd.DatetimeIndex(dates))
    
    # Handle varying data lengths
    if len(returns_series) == 0:
        warnings.warn("Empty returns data provided")
        ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                transform=ax.transAxes, fontsize=14)
        ax.set_title(title)
        if save_path:
            fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
        return fig
    
    # Ensure index is datetime
    if not isinstance(returns_series.index, pd.DatetimeIndex):
        if dates is not None:
            returns_series.index = pd.DatetimeIndex(dates)
        else:
            warnings.warn("Cannot create monthly heatmap without date information")
            ax.text(0.5, 0.5, 'Date information required', ha='center', va='center',
                    transform=ax.transAxes, fontsize=14)
            ax.set_title(title)
            if save_path:
                fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
            return fig
    
    # Aggregate to monthly returns
    monthly_returns = returns_series.resample('ME').apply(lambda x: (1 + x).prod() - 1) * 100
    
    # Create pivot table for heatmap
    monthly_returns_df = pd.DataFrame({
        'Year': monthly_returns.index.year,
        'Month': monthly_returns.index.month,
        'Return': monthly_returns.values
    })
    
    if len(monthly_returns_df) == 0:
        warnings.warn("No monthly data to plot")
        ax.text(0.5, 0.5, 'Insufficient data', ha='center', va='center',
                transform=ax.transAxes, fontsize=14)
        ax.set_title(title)
        if save_path:
            fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
        return fig
    
    pivot_table = monthly_returns_df.pivot(index='Year', columns='Month', values='Return')
    
    # Plot heatmap
    sns.heatmap(pivot_table, annot=True, fmt='.2f', cmap='RdYlGn', center=0,
                cbar_kws={'label': 'Return (%)'}, ax=ax, linewidths=0.5)
    
    # Formatting
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Month', fontsize=11)
    ax.set_ylabel('Year', fontsize=11)
    
    # Set month names
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    ax.set_xticklabels(month_names, rotation=0)
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
    
    return fig


def plot_strategy_comparison(
    strategies_data: Dict[str, Union[pd.Series, np.ndarray]],
    dates: Optional[Union[pd.DatetimeIndex, np.ndarray, List]] = None,
    title: str = "Strategy Performance Comparison",
    theme: str = "default",
    figsize: Optional[Tuple[int, int]] = None,
    save_path: Optional[str] = None,
    dpi: int = 100,
) -> plt.Figure:
    """
    Plot multiple strategies for performance comparison.
    
    Parameters
    ----------
    strategies_data : dict
        Dictionary mapping strategy names to equity curves.
        Example: {'Strategy A': equity_array1, 'Strategy B': equity_array2}
    dates : pd.DatetimeIndex, np.ndarray, or list, optional
        Date indices for x-axis. If None, uses integer indices.
    title : str, optional
        Plot title. Default is "Strategy Performance Comparison".
    theme : str, optional
        Color theme. Options: 'default', 'dark', 'light', 'colorblind'.
    figsize : tuple, optional
        Figure size (width, height). If None, uses theme default.
    save_path : str, optional
        Path to save the figure. If None, figure is not saved.
    dpi : int, optional
        Resolution for saved figure. Default is 100.
    
    Returns
    -------
    plt.Figure
        The matplotlib figure object.
    """
    theme_config = get_theme(theme)
    
    if figsize is None:
        figsize = theme_config['figsize']
    
    plt.style.use(theme_config['style'])
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    
    if not strategies_data or len(strategies_data) == 0:
        warnings.warn("No strategy data provided")
        ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                transform=ax.transAxes, fontsize=14)
        ax.set_title(title)
        if save_path:
            fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
        return fig
    
    # Use a color palette
    colors = plt.cm.Set2(np.linspace(0, 1, len(strategies_data)))
    
    for idx, (strategy_name, equity_data) in enumerate(strategies_data.items()):
        # Handle different input types
        if isinstance(equity_data, pd.Series):
            equity_values = equity_data.values
            if dates is None and hasattr(equity_data, 'index'):
                dates = equity_data.index
        else:
            equity_values = np.asarray(equity_data)
        
        # Handle varying data lengths
        if len(equity_values) == 0:
            warnings.warn(f"Empty data for strategy: {strategy_name}")
            continue
        
        # Create x-axis
        if dates is None:
            x_values = np.arange(len(equity_values))
        else:
            x_values = dates[:len(equity_values)] if len(dates) >= len(equity_values) else dates
        
        # Normalize to starting value of 100
        normalized_values = (equity_values / equity_values[0]) * 100
        
        # Plot strategy
        ax.plot(x_values, normalized_values,
                color=colors[idx], linewidth=2, label=strategy_name, alpha=0.8)
    
    # Formatting
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Date' if dates is not None else 'Time Period', fontsize=11)
    ax.set_ylabel('Normalized Performance (Base = 100)', fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best', framealpha=0.9)
    
    if dates is not None and len(x_values) > 0 and isinstance(x_values[0], (datetime, pd.Timestamp)):
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        fig.autofmt_xdate()
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
    
    return fig


def plot_price_with_trades(
    price_data: Union[pd.Series, pd.DataFrame, np.ndarray],
    dates: Optional[Union[pd.DatetimeIndex, np.ndarray, List]] = None,
    buy_signals: Optional[Union[pd.Series, np.ndarray, List]] = None,
    sell_signals: Optional[Union[pd.Series, np.ndarray, List]] = None,
    indicators: Optional[Dict[str, Union[pd.Series, np.ndarray]]] = None,
    title: str = "Price Chart with Trade Signals",
    theme: str = "default",
    figsize: Optional[Tuple[int, int]] = None,
    save_path: Optional[str] = None,
    dpi: int = 100,
) -> plt.Figure:
    """
    Plot price chart with trade entry/exit markers and optional indicators.
    
    Parameters
    ----------
    price_data : pd.Series, pd.DataFrame, or np.ndarray
        Price data. If DataFrame, uses first column.
    dates : pd.DatetimeIndex, np.ndarray, or list, optional
        Date indices for x-axis. If None, uses integer indices.
    buy_signals : pd.Series, np.ndarray, or list, optional
        Boolean array or indices indicating buy points.
    sell_signals : pd.Series, np.ndarray, or list, optional
        Boolean array or indices indicating sell points.
    indicators : dict, optional
        Dictionary of indicator name to indicator values for overlay.
        Example: {'SMA_20': sma_values, 'SMA_50': sma_values}
    title : str, optional
        Plot title. Default is "Price Chart with Trade Signals".
    theme : str, optional
        Color theme. Options: 'default', 'dark', 'light', 'colorblind'.
    figsize : tuple, optional
        Figure size (width, height). If None, uses theme default.
    save_path : str, optional
        Path to save the figure. If None, figure is not saved.
    dpi : int, optional
        Resolution for saved figure. Default is 100.
    
    Returns
    -------
    plt.Figure
        The matplotlib figure object.
    """
    theme_config = get_theme(theme)
    
    if figsize is None:
        figsize = theme_config['figsize']
    
    plt.style.use(theme_config['style'])
    fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
    
    # Handle different input types
    if isinstance(price_data, pd.DataFrame):
        price_values = price_data.iloc[:, 0].values
        if dates is None and hasattr(price_data, 'index'):
            dates = price_data.index
    elif isinstance(price_data, pd.Series):
        price_values = price_data.values
        if dates is None and hasattr(price_data, 'index'):
            dates = price_data.index
    else:
        price_values = np.asarray(price_data)
    
    # Handle varying data lengths
    if len(price_values) == 0:
        warnings.warn("Empty price data provided")
        ax.text(0.5, 0.5, 'No data available', ha='center', va='center',
                transform=ax.transAxes, fontsize=14)
        ax.set_title(title)
        if save_path:
            fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
        return fig
    
    # Create x-axis
    if dates is None:
        x_values = np.arange(len(price_values))
    else:
        x_values = dates
    
    # Plot price
    ax.plot(x_values, price_values,
            color=theme_config['colors']['price'],
            linewidth=2, label='Price', alpha=0.9)
    
    # Plot indicators if provided
    if indicators:
        indicator_colors = plt.cm.tab10(np.linspace(0, 1, len(indicators)))
        for idx, (indicator_name, indicator_values) in enumerate(indicators.items()):
            indicator_array = np.asarray(indicator_values)
            if len(indicator_array) == len(price_values):
                ax.plot(x_values, indicator_array,
                       color=indicator_colors[idx],
                       linewidth=1.5, label=indicator_name,
                       alpha=0.7, linestyle='--')
            else:
                warnings.warn(f"Indicator {indicator_name} length doesn't match price data")
    
    # Plot buy signals
    if buy_signals is not None:
        buy_array = np.asarray(buy_signals)
        if buy_array.dtype == bool:
            buy_indices = np.where(buy_array)[0]
        else:
            buy_indices = buy_array
        
        if len(buy_indices) > 0:
            buy_indices = buy_indices[buy_indices < len(price_values)]
            ax.scatter(x_values[buy_indices], price_values[buy_indices],
                      color=theme_config['colors']['buy_marker'],
                      marker='^', s=100, label='Buy', zorder=5,
                      edgecolors='black', linewidths=1.5)
    
    # Plot sell signals
    if sell_signals is not None:
        sell_array = np.asarray(sell_signals)
        if sell_array.dtype == bool:
            sell_indices = np.where(sell_array)[0]
        else:
            sell_indices = sell_array
        
        if len(sell_indices) > 0:
            sell_indices = sell_indices[sell_indices < len(price_values)]
            ax.scatter(x_values[sell_indices], price_values[sell_indices],
                      color=theme_config['colors']['sell_marker'],
                      marker='v', s=100, label='Sell', zorder=5,
                      edgecolors='black', linewidths=1.5)
    
    # Formatting
    ax.set_title(title, fontsize=14, fontweight='bold', pad=20)
    ax.set_xlabel('Date' if dates is not None else 'Time Period', fontsize=11)
    ax.set_ylabel('Price', fontsize=11)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best', framealpha=0.9)
    
    if dates is not None and len(x_values) > 0 and isinstance(x_values[0], (datetime, pd.Timestamp)):
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        fig.autofmt_xdate()
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
    
    return fig


def create_dashboard(
    equity_data: Union[pd.Series, np.ndarray],
    returns_data: Optional[Union[pd.Series, np.ndarray]] = None,
    dates: Optional[Union[pd.DatetimeIndex, np.ndarray, List]] = None,
    price_data: Optional[Union[pd.Series, np.ndarray]] = None,
    buy_signals: Optional[Union[pd.Series, np.ndarray]] = None,
    sell_signals: Optional[Union[pd.Series, np.ndarray]] = None,
    theme: str = "default",
    save_path: Optional[str] = None,
    dpi: int = 100,
) -> plt.Figure:
    """
    Create a comprehensive dashboard with multiple subplots.
    
    Parameters
    ----------
    equity_data : pd.Series or np.ndarray
        Equity values over time.
    returns_data : pd.Series or np.ndarray, optional
        Returns data for monthly heatmap.
    dates : pd.DatetimeIndex, np.ndarray, or list, optional
        Date indices.
    price_data : pd.Series or np.ndarray, optional
        Price data for trade chart.
    buy_signals : pd.Series or np.ndarray, optional
        Buy signal indicators.
    sell_signals : pd.Series or np.ndarray, optional
        Sell signal indicators.
    theme : str, optional
        Color theme.
    save_path : str, optional
        Path to save the figure.
    dpi : int, optional
        Resolution for saved figure.
    
    Returns
    -------
    plt.Figure
        The matplotlib figure object.
    """
    theme_config = get_theme(theme)
    plt.style.use(theme_config['style'])
    
    # Determine number of subplots
    n_plots = 2  # Always have equity and drawdown
    if price_data is not None:
        n_plots += 1
    if returns_data is not None:
        n_plots += 1
    
    fig = plt.figure(figsize=(16, 4 * n_plots), dpi=dpi)
    gs = fig.add_gridspec(n_plots, 1, hspace=0.3)
    
    plot_idx = 0
    
    # Equity curve
    ax1 = fig.add_subplot(gs[plot_idx])
    plot_idx += 1
    
    if isinstance(equity_data, pd.Series):
        equity_values = equity_data.values
        if dates is None:
            dates = equity_data.index
    else:
        equity_values = np.asarray(equity_data)
    
    x_values = dates if dates is not None else np.arange(len(equity_values))
    
    ax1.plot(x_values, equity_values,
             color=theme_config['colors']['equity'],
             linewidth=2, alpha=0.9)
    ax1.fill_between(x_values, equity_values, alpha=0.2,
                     color=theme_config['colors']['equity'])
    ax1.set_title('Equity Curve', fontsize=14, fontweight='bold', pad=20)
    ax1.set_ylabel('Portfolio Value', fontsize=11)
    ax1.grid(True, alpha=0.3)
    
    # Drawdown
    ax2 = fig.add_subplot(gs[plot_idx])
    plot_idx += 1
    
    running_max = np.maximum.accumulate(equity_values)
    drawdown = (equity_values - running_max) / running_max * 100
    
    ax2.fill_between(x_values, drawdown, 0,
                     color=theme_config['colors']['drawdown'],
                     alpha=0.6)
    ax2.plot(x_values, drawdown,
             color=theme_config['colors']['drawdown'],
             linewidth=1.5, alpha=0.9)
    ax2.axhline(y=0, color='gray', linestyle='-', linewidth=1, alpha=0.5)
    ax2.set_title('Drawdown', fontsize=14, fontweight='bold', pad=20)
    ax2.set_ylabel('Drawdown (%)', fontsize=11)
    ax2.grid(True, alpha=0.3)
    
    # Price with trades
    if price_data is not None:
        ax3 = fig.add_subplot(gs[plot_idx])
        plot_idx += 1
        
        price_values = np.asarray(price_data) if not isinstance(price_data, (pd.Series, np.ndarray)) else price_data
        
        ax3.plot(x_values[:len(price_values)], price_values,
                color=theme_config['colors']['price'],
                linewidth=2, alpha=0.9, label='Price')
        
        if buy_signals is not None:
            buy_array = np.asarray(buy_signals)
            if buy_array.dtype == bool:
                buy_indices = np.where(buy_array)[0]
            else:
                buy_indices = buy_array
            
            if len(buy_indices) > 0:
                buy_indices = buy_indices[buy_indices < len(price_values)]
                ax3.scatter(x_values[buy_indices], price_values[buy_indices],
                           color=theme_config['colors']['buy_marker'],
                           marker='^', s=100, label='Buy', zorder=5,
                           edgecolors='black', linewidths=1.5)
        
        if sell_signals is not None:
            sell_array = np.asarray(sell_signals)
            if sell_array.dtype == bool:
                sell_indices = np.where(sell_array)[0]
            else:
                sell_indices = sell_array
            
            if len(sell_indices) > 0:
                sell_indices = sell_indices[sell_indices < len(price_values)]
                ax3.scatter(x_values[sell_indices], price_values[sell_indices],
                           color=theme_config['colors']['sell_marker'],
                           marker='v', s=100, label='Sell', zorder=5,
                           edgecolors='black', linewidths=1.5)
        
        ax3.set_title('Price with Trade Signals', fontsize=14, fontweight='bold', pad=20)
        ax3.set_ylabel('Price', fontsize=11)
        ax3.grid(True, alpha=0.3)
        ax3.legend(loc='best', framealpha=0.9)
    
    # Format x-axis for date plots
    if dates is not None and len(x_values) > 0 and isinstance(x_values[0], (datetime, pd.Timestamp)):
        for ax in fig.get_axes():
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
        fig.autofmt_xdate()
    
    plt.tight_layout()
    
    if save_path:
        fig.savefig(save_path, dpi=dpi, bbox_inches='tight')
    
    return fig

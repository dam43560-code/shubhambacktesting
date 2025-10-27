"""
Visualization module for trading strategy analysis.

This module provides utilities for creating various financial visualizations
including equity curves, drawdown charts, monthly returns heatmaps, and
price charts with trade markers.
"""

from .plot_utils import (
    plot_equity_curve,
    plot_drawdown,
    plot_monthly_returns_heatmap,
    plot_strategy_comparison,
    plot_price_with_trades,
    create_dashboard,
)

from .styles import get_theme, THEMES

__all__ = [
    'plot_equity_curve',
    'plot_drawdown',
    'plot_monthly_returns_heatmap',
    'plot_strategy_comparison',
    'plot_price_with_trades',
    'create_dashboard',
    'get_theme',
    'THEMES',
]

__version__ = '1.0.0'

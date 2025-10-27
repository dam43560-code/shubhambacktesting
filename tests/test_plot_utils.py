"""
Basic tests for visualization module.
"""

import numpy as np
import pandas as pd
import pytest
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from visualization import (
    plot_equity_curve,
    plot_drawdown,
    plot_monthly_returns_heatmap,
    plot_strategy_comparison,
    plot_price_with_trades,
    create_dashboard,
)


def test_plot_equity_curve_with_numpy():
    """Test equity curve with numpy array."""
    equity = np.array([10000, 10100, 10050, 10200, 10300])
    dates = pd.date_range('2023-01-01', periods=5, freq='D')
    
    fig = plot_equity_curve(equity, dates=dates)
    assert fig is not None


def test_plot_equity_curve_with_pandas():
    """Test equity curve with pandas Series."""
    dates = pd.date_range('2023-01-01', periods=5, freq='D')
    equity = pd.Series([10000, 10100, 10050, 10200, 10300], index=dates)
    
    fig = plot_equity_curve(equity)
    assert fig is not None


def test_plot_equity_curve_empty():
    """Test equity curve with empty data."""
    equity = np.array([])
    
    fig = plot_equity_curve(equity)
    assert fig is not None


def test_plot_drawdown():
    """Test drawdown chart."""
    equity = np.array([10000, 10100, 10050, 10200, 10300])
    dates = pd.date_range('2023-01-01', periods=5, freq='D')
    
    fig = plot_drawdown(equity, dates=dates)
    assert fig is not None


def test_plot_monthly_returns_heatmap():
    """Test monthly returns heatmap."""
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    returns = np.random.randn(100) * 0.02
    
    fig = plot_monthly_returns_heatmap(returns, dates=dates)
    assert fig is not None


def test_plot_strategy_comparison():
    """Test strategy comparison plot."""
    dates = pd.date_range('2023-01-01', periods=50, freq='D')
    strategies = {
        'Strategy A': np.cumsum(np.random.randn(50) * 100) + 10000,
        'Strategy B': np.cumsum(np.random.randn(50) * 80) + 10000,
    }
    
    fig = plot_strategy_comparison(strategies, dates=dates)
    assert fig is not None


def test_plot_price_with_trades():
    """Test price chart with trade signals."""
    dates = pd.date_range('2023-01-01', periods=50, freq='D')
    prices = 100 + np.cumsum(np.random.randn(50) * 2)
    buy_signals = [5, 15, 30]
    sell_signals = [10, 25, 40]
    
    fig = plot_price_with_trades(
        prices, 
        dates=dates,
        buy_signals=buy_signals,
        sell_signals=sell_signals
    )
    assert fig is not None


def test_plot_price_with_indicators():
    """Test price chart with indicators."""
    dates = pd.date_range('2023-01-01', periods=50, freq='D')
    prices = 100 + np.cumsum(np.random.randn(50) * 2)
    sma = pd.Series(prices).rolling(10).mean().values
    
    indicators = {'SMA 10': sma}
    
    fig = plot_price_with_trades(
        prices,
        dates=dates,
        indicators=indicators
    )
    assert fig is not None


def test_create_dashboard():
    """Test comprehensive dashboard."""
    dates = pd.date_range('2023-01-01', periods=100, freq='D')
    equity = 10000 + np.cumsum(np.random.randn(100) * 100)
    returns = np.random.randn(100) * 0.02
    prices = 100 + np.cumsum(np.random.randn(100) * 2)
    
    fig = create_dashboard(
        equity_data=equity,
        returns_data=returns,
        dates=dates,
        price_data=prices,
    )
    assert fig is not None


def test_different_themes():
    """Test different color themes."""
    equity = np.array([10000, 10100, 10050, 10200, 10300])
    dates = pd.date_range('2023-01-01', periods=5, freq='D')
    
    themes = ['default', 'dark', 'light', 'colorblind']
    
    for theme in themes:
        fig = plot_equity_curve(equity, dates=dates, theme=theme)
        assert fig is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

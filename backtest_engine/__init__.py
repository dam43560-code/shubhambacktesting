"""
Backtest Engine - A simple yet powerful backtesting framework for trading strategies
"""

__version__ = "1.0.0"
__author__ = "Backtest Engine Team"

from .data_fetcher import DataFetcher
from .strategy import Strategy, MovingAverageCrossoverStrategy, MeanReversionStrategy
from .engine import BacktestEngine
from .analytics import PerformanceAnalytics
from .visualizer import Visualizer

__all__ = [
    "DataFetcher",
    "Strategy",
    "MovingAverageCrossoverStrategy",
    "MeanReversionStrategy",
    "BacktestEngine",
    "PerformanceAnalytics",
    "Visualizer",
]

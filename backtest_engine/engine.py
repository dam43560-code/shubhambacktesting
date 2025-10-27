"""
Backtesting engine for executing strategies
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import logging
from .strategy import Strategy

logger = logging.getLogger(__name__)


class BacktestEngine:
    """
    Core backtesting engine that executes strategies and tracks performance
    """
    
    def __init__(
        self,
        initial_capital: float = 100000.0,
        commission: float = 0.001,
        slippage: float = 0.0005,
        risk_per_trade: float = 0.02,
        max_positions: int = 1
    ):
        """
        Initialize the backtesting engine
        
        Args:
            initial_capital: Starting capital
            commission: Commission per trade (as fraction)
            slippage: Slippage per trade (as fraction)
            risk_per_trade: Maximum risk per trade (as fraction of capital)
            max_positions: Maximum number of concurrent positions
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.risk_per_trade = risk_per_trade
        self.max_positions = max_positions
        
        self.results = None
        self.trades = []
        self.equity_curve = None
        
    def run(
        self,
        data: pd.DataFrame,
        strategy: Strategy,
        symbol: str = "Asset"
    ) -> Dict[str, Any]:
        """
        Run backtest with given strategy and data
        
        Args:
            data: Historical price data
            strategy: Trading strategy to backtest
            symbol: Symbol name for tracking
            
        Returns:
            Dictionary with backtest results
        """
        logger.info(f"Running backtest for {strategy.name}")
        
        # Generate signals
        signals = strategy.generate_signals(data)
        
        # Initialize tracking variables
        positions = pd.DataFrame(index=signals.index).fillna(0.0)
        positions['holdings'] = 0.0
        positions['cash'] = float(self.initial_capital)
        positions['total'] = float(self.initial_capital)
        positions['returns'] = 0.0
        
        current_position = 0
        entry_price = 0.0
        
        # Simulate trading
        for i in range(1, len(signals)):
            date = signals.index[i]
            price = data['Close'].iloc[i]
            signal = signals['signal'].iloc[i]
            
            # Copy previous values
            positions.iloc[i] = positions.iloc[i-1]
            
            # Check for buy signal
            if signal > 0 and current_position == 0:
                # Calculate position size
                position_size = self._calculate_position_size(
                    positions['cash'].iloc[i-1],
                    price
                )
                
                if position_size > 0:
                    # Execute buy
                    cost = position_size * price * (1 + self.commission + self.slippage)
                    
                    if cost <= positions['cash'].iloc[i-1]:
                        positions.loc[date, 'holdings'] = position_size
                        positions.loc[date, 'cash'] = positions['cash'].iloc[i-1] - cost
                        current_position = position_size
                        entry_price = price
                        
                        self.trades.append({
                            'date': date,
                            'type': 'BUY',
                            'price': price,
                            'size': position_size,
                            'cost': cost,
                            'capital': positions['cash'].iloc[i-1]
                        })
                        
                        logger.debug(f"BUY at {date}: {position_size} @ ${price:.2f}")
            
            # Check for sell signal
            elif signal < 0 and current_position > 0:
                # Execute sell
                proceeds = current_position * price * (1 - self.commission - self.slippage)
                positions.loc[date, 'holdings'] = 0
                positions.loc[date, 'cash'] = positions['cash'].iloc[i-1] + proceeds
                
                pnl = proceeds - (current_position * entry_price)
                
                self.trades.append({
                    'date': date,
                    'type': 'SELL',
                    'price': price,
                    'size': current_position,
                    'proceeds': proceeds,
                    'pnl': pnl,
                    'return': (price - entry_price) / entry_price
                })
                
                logger.debug(f"SELL at {date}: {current_position} @ ${price:.2f}, P&L: ${pnl:.2f}")
                
                current_position = 0
                entry_price = 0.0
            
            # Update holdings value
            if current_position > 0:
                positions.loc[date, 'holdings'] = current_position
            
            # Update total portfolio value
            holdings_value = positions['holdings'].iloc[i] * price
            positions.loc[date, 'total'] = positions['cash'].iloc[i] + holdings_value
            positions.loc[date, 'returns'] = (
                positions['total'].iloc[i] / positions['total'].iloc[i-1] - 1
            )
        
        # Close any open positions at the end
        if current_position > 0:
            final_price = data['Close'].iloc[-1]
            proceeds = current_position * final_price * (1 - self.commission - self.slippage)
            positions.iloc[-1, positions.columns.get_loc('cash')] += proceeds
            positions.iloc[-1, positions.columns.get_loc('holdings')] = 0
            positions.iloc[-1, positions.columns.get_loc('total')] = positions['cash'].iloc[-1]
            
            self.trades.append({
                'date': signals.index[-1],
                'type': 'SELL',
                'price': final_price,
                'size': current_position,
                'proceeds': proceeds,
                'pnl': proceeds - (current_position * entry_price),
                'return': (final_price - entry_price) / entry_price
            })
        
        self.equity_curve = positions
        
        # Compile results
        self.results = {
            'strategy': strategy.name,
            'symbol': symbol,
            'initial_capital': self.initial_capital,
            'final_capital': positions['total'].iloc[-1],
            'total_return': (positions['total'].iloc[-1] / self.initial_capital - 1),
            'total_trades': len([t for t in self.trades if t['type'] == 'BUY']),
            'winning_trades': len([t for t in self.trades if t['type'] == 'SELL' and t['pnl'] > 0]),
            'losing_trades': len([t for t in self.trades if t['type'] == 'SELL' and t['pnl'] < 0]),
            'positions': positions,
            'trades': pd.DataFrame(self.trades),
            'signals': signals,
            'data': data
        }
        
        logger.info(f"Backtest complete. Final capital: ${positions['total'].iloc[-1]:.2f}")
        
        return self.results
    
    def _calculate_position_size(self, available_cash: float, price: float) -> int:
        """Calculate position size based on risk management"""
        max_investment = available_cash * (1 - 0.05)  # Keep 5% cash buffer
        max_shares = int(max_investment / (price * (1 + self.commission + self.slippage)))
        return max_shares
    
    def get_equity_curve(self) -> pd.DataFrame:
        """Get the equity curve from the backtest"""
        return self.equity_curve
    
    def get_trades(self) -> pd.DataFrame:
        """Get all executed trades"""
        if self.trades:
            return pd.DataFrame(self.trades)
        return pd.DataFrame()

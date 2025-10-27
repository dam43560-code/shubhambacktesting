# Risk Management Integration Guide

This guide explains how to integrate the risk management module with the backtesting engine.

## Overview

The risk management module provides:
- **Position sizing**: Fixed, percentage-based, and Kelly criterion methods
- **Stop-loss/Take-profit**: Automated exit management
- **Risk controls**: Per-trade and portfolio-level limits
- **Drawdown protection**: Automatic trading halt on excessive drawdown

## Quick Start

```python
from backtester.risk import RiskManager, RiskConfig, PositionSizingMethod, StopLossConfig, TakeProfitConfig

# Configure risk management
risk_config = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=10.0,
    max_concurrent_positions=5,
    max_drawdown_pct=20.0,
    stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=5.0),
    take_profit_config=TakeProfitConfig(enabled=True, take_profit_pct=15.0)
)

# Create risk manager
risk_manager = RiskManager(default_risk_config=risk_config)
```

## Integration with Backtest Engine

### Step 1: Initialize Risk Manager

Add risk manager to your engine configuration:

```python
from backtester.engine import BacktestEngine
from backtester.risk import RiskManager, RiskConfig

# Create engine
engine = BacktestEngine(config=engine_config)

# Create and attach risk manager
risk_manager = RiskManager(default_risk_config=risk_config)
engine.risk_manager = risk_manager
```

### Step 2: Modify Signal Processing

When processing signals, use risk manager to calculate position sizes:

```python
def _process_signal_event(self, event: SignalEvent):
    # Get current portfolio state
    portfolio = self._get_portfolio_for_strategy(event.strategy_id)
    available_capital = portfolio.cash
    portfolio_equity = portfolio.get_total_equity()
    num_positions = len([p for p in portfolio.positions.values() if p.quantity != 0])
    
    # Get current price
    market_data = self._get_current_market_data(event.symbol)
    current_price = market_data.close if market_data else 0
    
    # Calculate risk-adjusted position size
    if hasattr(self, 'risk_manager') and self.risk_manager:
        quantity = self.risk_manager.calculate_position_size(
            strategy_id=event.strategy_id,
            symbol=event.symbol,
            signal_strength=event.strength,
            current_price=current_price,
            available_capital=available_capital,
            portfolio_equity=portfolio_equity,
            num_positions=num_positions,
            metadata=event.metadata
        )
    else:
        # Fallback to default sizing
        quantity = 100.0
    
    if quantity <= 0:
        return
    
    # Create order with risk-adjusted size
    order = Order(
        strategy_id=event.strategy_id,
        symbol=event.symbol,
        order_type=OrderType.MARKET,
        side=OrderSide.BUY if event.signal_type == "buy" else OrderSide.SELL,
        quantity=quantity,
        timestamp=event.timestamp
    )
    
    self.put_event(OrderEvent(
        timestamp=event.timestamp,
        order_id=order.order_id,
        strategy_id=event.strategy_id,
        symbol=event.symbol,
        order_type=order.order_type.value,
        side=order.side.value,
        quantity=quantity
    ))
```

### Step 3: Track Positions for Stops

When fills are processed, register positions with risk manager:

```python
def _process_fill_event(self, event: FillEvent):
    portfolio = self._get_portfolio_for_strategy(event.strategy_id)
    portfolio.process_fill(event)
    
    # Track position for stop-loss/take-profit
    if hasattr(self, 'risk_manager') and self.risk_manager:
        if event.side.lower() == "buy":
            self.risk_manager.on_position_opened(
                strategy_id=event.strategy_id,
                symbol=event.symbol,
                entry_price=event.fill_price,
                quantity=event.quantity,
                side="buy"
            )
        else:
            # Check if this closes a position
            position = portfolio.positions.get(event.symbol)
            if position and position.quantity == 0:
                self.risk_manager.on_position_closed(event.strategy_id, event.symbol)
```

### Step 4: Check Stops on Market Data

On each market data update, check for stop/target triggers:

```python
def _process_market_data_event(self, event: MarketDataEvent):
    # Update portfolio prices
    for portfolio in self.portfolios.values():
        portfolio.update_current_price(event.symbol, event.close)
    
    # Check for stop-loss/take-profit exits
    if hasattr(self, 'risk_manager') and self.risk_manager:
        for strategy_id in self.strategies.keys():
            exit_reason = self.risk_manager.check_stops_and_targets(
                strategy_id=strategy_id,
                symbol=event.symbol,
                current_price=event.close
            )
            
            if exit_reason:
                portfolio = self._get_portfolio_for_strategy(strategy_id)
                position = portfolio.positions.get(event.symbol)
                
                if position and position.quantity > 0:
                    # Create exit order
                    order = Order(
                        strategy_id=strategy_id,
                        symbol=event.symbol,
                        order_type=OrderType.MARKET,
                        side=OrderSide.SELL,  # Exit long position
                        quantity=position.quantity,
                        timestamp=event.timestamp
                    )
                    
                    self.put_event(OrderEvent(
                        timestamp=event.timestamp,
                        order_id=order.order_id,
                        strategy_id=strategy_id,
                        symbol=event.symbol,
                        order_type=order.order_type.value,
                        side=order.side.value,
                        quantity=position.quantity,
                        metadata={'exit_reason': exit_reason}
                    ))
    
    # Process strategy signals
    for strategy in self.strategies.values():
        signals = strategy.on_market_data(event)
        if signals:
            if not isinstance(signals, list):
                signals = [signals]
            for signal in signals:
                self.put_event(signal)
```

### Step 5: Update Equity for Drawdown Monitoring

Periodically update equity for drawdown tracking:

```python
def run(self, market_data: pd.DataFrame, symbols: Optional[List[str]] = None):
    # ... existing code ...
    
    for idx, row in market_data.iterrows():
        # ... process events ...
        
        # Update equity for risk monitoring
        if hasattr(self, 'risk_manager') and self.risk_manager:
            for strategy_id, portfolio in self.portfolios.items():
                current_equity = portfolio.get_total_equity()
                self.risk_manager.update_equity(strategy_id, current_equity, timestamp)
```

## Complete Integration Example

```python
from backtester.engine import BacktestEngine, EngineConfig
from backtester.risk import RiskManager, RiskConfig, PositionSizingMethod, StopLossConfig, TakeProfitConfig
from backtester.strategy import BaseStrategy

# Configure engine
engine_config = EngineConfig(
    initial_capital=100000.0,
    commission_pct=0.001,
    slippage_model="fixed"
)

# Configure risk management
risk_config = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=10.0,
    max_concurrent_positions=5,
    max_capital_per_trade_pct=20.0,
    max_drawdown_pct=15.0,
    stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=5.0),
    take_profit_config=TakeProfitConfig(enabled=True, take_profit_pct=15.0)
)

# Create engine and risk manager
engine = BacktestEngine(config=engine_config)
risk_manager = RiskManager(default_risk_config=risk_config)

# Attach risk manager to engine
engine.risk_manager = risk_manager

# Add strategies
strategy = MyStrategy(strategy_id="my_strategy")
engine.add_strategy(strategy)

# Run backtest
results = engine.run(market_data, symbols=["AAPL", "GOOGL", "MSFT"])

# Analyze results with risk metrics
print(f"Total Return: {results['summary']['total_return_pct']:.2f}%")
print(f"Number of Trades: {len(results['trades'])}")

# Get risk information
for strategy_id in engine.strategies.keys():
    drawdown_info = risk_manager.get_drawdown_info(strategy_id)
    print(f"\n{strategy_id} Risk Metrics:")
    print(f"  Peak Equity: ${drawdown_info['peak_equity']:,.2f}")
    print(f"  Max Drawdown: {drawdown_info['current_drawdown_pct']:.2f}%")
    print(f"  Trading Blocked: {drawdown_info['trading_blocked']}")
```

## Strategy-Specific Risk Configuration

Different strategies can have different risk profiles:

```python
from backtester.risk import StrategyRiskConfig

# Default risk for all strategies
default_risk = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=5.0
)

# Aggressive strategy with higher allocation
aggressive_risk = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=15.0,
    max_concurrent_positions=3,
    stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=10.0)
)

# Conservative strategy with tighter controls
conservative_risk = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=3.0,
    max_concurrent_positions=10,
    stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=3.0)
)

# Create risk manager with strategy-specific configs
risk_manager = RiskManager(
    default_risk_config=default_risk,
    strategy_risk_configs={
        "aggressive": StrategyRiskConfig("aggressive", aggressive_risk),
        "conservative": StrategyRiskConfig("conservative", conservative_risk)
    }
)
```

## Kelly Criterion Integration

For strategies with historical performance data:

```python
# Calculate strategy metrics
win_rate = num_wins / total_trades
avg_win = total_profit / num_wins
avg_loss = abs(total_loss / num_losses)
win_loss_ratio = avg_win / avg_loss

# Configure Kelly sizing with strategy metrics
risk_config = RiskConfig(
    position_sizing_method=PositionSizingMethod.KELLY,
    kelly_win_rate=win_rate,
    kelly_win_loss_ratio=win_loss_ratio,
    kelly_max_fraction=0.25  # Cap at 25% to be conservative
)

# Or pass metrics dynamically via signal metadata
signal = SignalEvent(
    timestamp=timestamp,
    strategy_id="my_strategy",
    symbol="AAPL",
    signal_type="buy",
    strength=1.0,
    metadata={
        'win_rate': 0.65,
        'win_loss_ratio': 2.5
    }
)
```

## Custom Stop-Loss/Take-Profit

Override default stops on a per-position basis:

```python
# Open position with custom stops
risk_manager.on_position_opened(
    strategy_id="my_strategy",
    symbol="AAPL",
    entry_price=150.0,
    quantity=100,
    side="buy",
    custom_stop_loss_pct=3.0,      # Tighter stop than default
    custom_take_profit_pct=20.0    # Higher target than default
)
```

## Monitoring and Logging

Enable detailed logging to track risk decisions:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('backtester.risk')
logger.setLevel(logging.DEBUG)
```

The risk manager logs:
- Position size calculations and adjustments
- Stop-loss/take-profit triggers
- Drawdown monitoring and trading blocks
- Concurrent position limits
- Capital allocation decisions

## Best Practices

1. **Start Conservative**: Begin with lower position sizes and work up
2. **Test Thoroughly**: Backtest risk settings before live use
3. **Monitor Drawdowns**: Use max_drawdown_pct to protect capital
4. **Align with Strategy**: Match risk settings to strategy characteristics
5. **Use Kelly Carefully**: Kelly can be aggressive; use max_kelly_fraction
6. **Log Everything**: Enable logging to understand risk decisions
7. **Regular Review**: Periodically review and adjust risk parameters
8. **Per-Strategy Config**: Use different risk profiles for different strategies

## Examples

See the following files for complete examples:
- `examples/risk_management_demo.py` - Standalone risk management demos
- `tests/test_risk_management.py` - Unit tests with usage patterns

## API Reference

See `backtester/risk/README.md` for detailed API documentation.

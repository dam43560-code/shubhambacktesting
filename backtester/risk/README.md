# Risk Management Module

The Risk Management module provides comprehensive position sizing, stop-loss/take-profit management, and portfolio-level risk controls for trading strategies.

## Features

### 1. Position Sizing Methods

#### Fixed Size
- Fixed number of shares/contracts per trade
- Can be scaled by signal strength

```python
from backtester.risk import RiskConfig, PositionSizingMethod

risk_config = RiskConfig(
    position_sizing_method=PositionSizingMethod.FIXED,
    fixed_quantity=100.0
)
```

#### Percentage of Equity
- Allocates a percentage of portfolio equity per trade
- Automatically adjusts position size as equity grows/shrinks

```python
risk_config = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=10.0  # 10% of equity per trade
)
```

#### Kelly Criterion
- Optimal position sizing based on win rate and win/loss ratio
- Can use strategy-specific metrics or defaults
- Includes safety cap (max_kelly_fraction)

```python
risk_config = RiskConfig(
    position_sizing_method=PositionSizingMethod.KELLY,
    kelly_win_rate=0.6,
    kelly_win_loss_ratio=2.0,
    kelly_max_fraction=0.25  # Max 25% of capital
)
```

### 2. Stop-Loss and Take-Profit

#### Fixed Stop-Loss
- Set percentage-based stop-loss on entry
- Triggers exit when price crosses threshold

```python
from backtester.risk import StopLossConfig

stop_config = StopLossConfig(
    enabled=True,
    stop_loss_pct=5.0  # Exit at 5% loss
)
```

#### Trailing Stop-Loss
- Dynamically adjusts stop as price moves favorably
- Locks in profits while allowing position to grow

```python
stop_config = StopLossConfig(
    enabled=True,
    trailing_stop_pct=5.0  # Trail by 5%
)
```

#### Take-Profit Targets
- Automatically exit at profit target
- Ensures gains are captured

```python
from backtester.risk import TakeProfitConfig

take_profit_config = TakeProfitConfig(
    enabled=True,
    take_profit_pct=15.0  # Exit at 15% profit
)
```

### 3. Risk Controls

#### Per-Trade Controls

**Max Capital Per Trade**
```python
risk_config = RiskConfig(
    max_capital_per_trade=10000.0,  # Absolute limit
    # OR
    max_capital_per_trade_pct=15.0  # Percentage of equity
)
```

**Max Concurrent Positions**
```python
risk_config = RiskConfig(
    max_concurrent_positions=5  # Max 5 open positions
)
```

**Position Size Limits**
```python
risk_config = RiskConfig(
    min_position_size=10.0,   # Minimum shares to trade
    max_position_size=1000.0  # Maximum shares per position
)
```

#### Portfolio-Level Controls

**Max Drawdown Stop**
- Halts new trades when drawdown exceeds threshold
- Automatically resumes when equity recovers

```python
risk_config = RiskConfig(
    max_drawdown_pct=20.0  # Stop trading at 20% drawdown
)
```

### 4. Strategy-Specific Configuration

Different strategies can have different risk profiles:

```python
from backtester.risk import RiskManager, StrategyRiskConfig

default_risk = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=5.0
)

aggressive_risk = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=15.0,
    stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=10.0)
)

manager = RiskManager(
    default_risk_config=default_risk,
    strategy_risk_configs={
        "aggressive_strategy": StrategyRiskConfig(
            strategy_id="aggressive_strategy",
            risk_config=aggressive_risk
        )
    }
)
```

## Usage Example

```python
from backtester.risk import (
    RiskManager,
    RiskConfig,
    PositionSizingMethod,
    StopLossConfig,
    TakeProfitConfig
)

# Configure risk management
risk_config = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=10.0,
    max_concurrent_positions=3,
    max_drawdown_pct=20.0,
    stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=5.0),
    take_profit_config=TakeProfitConfig(enabled=True, take_profit_pct=15.0)
)

manager = RiskManager(default_risk_config=risk_config)

# Calculate position size
size = manager.calculate_position_size(
    strategy_id="my_strategy",
    symbol="AAPL",
    signal_strength=1.0,
    current_price=150.0,
    available_capital=50000.0,
    portfolio_equity=100000.0,
    num_positions=1
)

# Track position for stops/targets
manager.on_position_opened(
    strategy_id="my_strategy",
    symbol="AAPL",
    entry_price=150.0,
    quantity=size,
    side="buy"
)

# Check for stop-loss or take-profit triggers
exit_reason = manager.check_stops_and_targets(
    strategy_id="my_strategy",
    symbol="AAPL",
    current_price=145.0  # Returns "stop_loss" if triggered
)

# Update equity for drawdown monitoring
manager.update_equity("my_strategy", 95000.0)

# Check if trading is blocked
if manager.is_trading_blocked("my_strategy"):
    print("Trading halted due to drawdown limit")
```

## Integration with Backtest Engine

The risk manager integrates seamlessly with the backtest engine during signal processing:

1. **Signal Generation**: Strategy generates signals
2. **Position Sizing**: Risk manager calculates appropriate position size
3. **Order Placement**: Engine creates orders with risk-adjusted sizes
4. **Fill Processing**: Risk manager tracks positions for stops/targets
5. **Market Data Updates**: Risk manager checks stop/take-profit conditions
6. **Equity Updates**: Risk manager monitors drawdown limits

## Best Practices

1. **Start Conservative**: Begin with lower position sizes and tighter stops
2. **Test Thoroughly**: Backtest risk settings before live trading
3. **Monitor Drawdowns**: Use max_drawdown_pct to protect capital
4. **Adjust to Strategy**: Align risk settings with strategy characteristics
5. **Use Kelly Carefully**: Kelly criterion can be aggressive; use max_kelly_fraction
6. **Log Everything**: Enable logging to understand risk decisions

## API Reference

### RiskManager

Main class for managing risk across strategies.

**Methods:**
- `calculate_position_size()`: Calculate risk-adjusted position size
- `on_position_opened()`: Register position for stop/target tracking
- `on_position_closed()`: Unregister position
- `check_stops_and_targets()`: Check if exits should trigger
- `update_equity()`: Update equity for drawdown monitoring
- `is_trading_blocked()`: Check if drawdown limit exceeded

### RiskConfig

Configuration for risk management behavior.

**Key Parameters:**
- `position_sizing_method`: Fixed, Percent Equity, or Kelly
- `max_concurrent_positions`: Limit open positions
- `max_capital_per_trade`: Limit capital per position
- `max_drawdown_pct`: Portfolio drawdown limit
- `stop_loss_config`: Stop-loss configuration
- `take_profit_config`: Take-profit configuration

### StopLossConfig

Configuration for stop-loss behavior.

**Parameters:**
- `enabled`: Enable stop-loss
- `stop_loss_pct`: Fixed stop percentage
- `trailing_stop_pct`: Trailing stop percentage

### TakeProfitConfig

Configuration for take-profit behavior.

**Parameters:**
- `enabled`: Enable take-profit
- `take_profit_pct`: Profit target percentage

## Examples

See `examples/risk_management_demo.py` for comprehensive demonstrations of all features.

## Tests

Run tests with:
```bash
python -m pytest tests/test_risk_management.py -v
```

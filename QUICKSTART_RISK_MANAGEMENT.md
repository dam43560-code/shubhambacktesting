# Risk Management - Quick Start Guide

## Installation & Setup

```python
from backtester.risk import (
    RiskManager,
    RiskConfig,
    PositionSizingMethod,
    StopLossConfig,
    TakeProfitConfig
)
```

## Basic Usage (3 Steps)

### 1. Configure Risk Settings

```python
risk_config = RiskConfig(
    # Choose sizing method
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=10.0,  # 10% of equity per trade
    
    # Set limits
    max_concurrent_positions=5,
    max_drawdown_pct=20.0,
    
    # Configure stops
    stop_loss_config=StopLossConfig(
        enabled=True,
        stop_loss_pct=5.0  # 5% stop
    ),
    
    # Configure targets
    take_profit_config=TakeProfitConfig(
        enabled=True,
        take_profit_pct=15.0  # 15% target
    )
)
```

### 2. Create Risk Manager

```python
manager = RiskManager(default_risk_config=risk_config)
```

### 3. Use in Trading Loop

```python
# Calculate position size
size = manager.calculate_position_size(
    strategy_id="my_strategy",
    symbol="AAPL",
    signal_strength=1.0,
    current_price=150.0,
    available_capital=50000.0,
    portfolio_equity=100000.0,
    num_positions=2
)

# Register position
if size > 0:
    manager.on_position_opened(
        strategy_id="my_strategy",
        symbol="AAPL",
        entry_price=150.0,
        quantity=size,
        side="buy"
    )

# Check stops/targets (on each price update)
exit_reason = manager.check_stops_and_targets(
    strategy_id="my_strategy",
    symbol="AAPL",
    current_price=145.0  # Returns "stop_loss" or "take_profit" if triggered
)

# Update equity (periodically)
manager.update_equity("my_strategy", 95000.0)
```

## Position Sizing Methods

### Fixed Size
```python
RiskConfig(
    position_sizing_method=PositionSizingMethod.FIXED,
    fixed_quantity=100.0
)
```

### Percentage of Equity
```python
RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=10.0  # 10% per trade
)
```

### Kelly Criterion
```python
RiskConfig(
    position_sizing_method=PositionSizingMethod.KELLY,
    kelly_win_rate=0.6,
    kelly_win_loss_ratio=2.0,
    kelly_max_fraction=0.25  # Cap at 25%
)
```

## Stop-Loss Options

### Fixed Stop
```python
StopLossConfig(
    enabled=True,
    stop_loss_pct=5.0  # Exit at 5% loss
)
```

### Trailing Stop
```python
StopLossConfig(
    enabled=True,
    trailing_stop_pct=5.0  # Trail by 5%
)
```

## Risk Controls

```python
RiskConfig(
    # Per-trade limits
    max_capital_per_trade=10000.0,        # Max $10k per trade
    max_capital_per_trade_pct=15.0,       # Or 15% of equity
    max_concurrent_positions=5,            # Max 5 open positions
    min_position_size=10.0,                # Min 10 shares
    
    # Portfolio limits
    max_drawdown_pct=20.0                  # Stop at 20% drawdown
)
```

## Strategy-Specific Configs

```python
from backtester.risk import StrategyRiskConfig

# Different configs for different strategies
aggressive = RiskConfig(percent_equity=15.0, max_concurrent_positions=3)
conservative = RiskConfig(percent_equity=3.0, max_concurrent_positions=10)

manager = RiskManager(
    default_risk_config=RiskConfig(percent_equity=5.0),
    strategy_risk_configs={
        "aggressive": StrategyRiskConfig("aggressive", aggressive),
        "conservative": StrategyRiskConfig("conservative", conservative)
    }
)
```

## Common Patterns

### Check if Trading Blocked
```python
if manager.is_trading_blocked("my_strategy"):
    print("Trading halted due to drawdown")
```

### Get Drawdown Info
```python
info = manager.get_drawdown_info("my_strategy")
print(f"Peak: ${info['peak_equity']:,.2f}")
print(f"Drawdown: {info['current_drawdown_pct']:.2f}%")
print(f"Blocked: {info['trading_blocked']}")
```

### Close Position
```python
manager.on_position_closed("my_strategy", "AAPL")
```

### Custom Stops per Position
```python
manager.on_position_opened(
    strategy_id="my_strategy",
    symbol="AAPL",
    entry_price=150.0,
    quantity=100,
    side="buy",
    custom_stop_loss_pct=3.0,      # Tighter stop
    custom_take_profit_pct=20.0    # Higher target
)
```

## Running Tests

```bash
# Unit tests
PYTHONPATH=/home/engine/project:$PYTHONPATH python tests/test_risk_management.py

# Integration tests
PYTHONPATH=/home/engine/project:$PYTHONPATH python tests/test_risk_integration.py

# Demo
PYTHONPATH=/home/engine/project:$PYTHONPATH python examples/risk_management_demo.py
```

## Complete Example

```python
from backtester.risk import (
    RiskManager, RiskConfig, PositionSizingMethod,
    StopLossConfig, TakeProfitConfig
)

# Setup
risk_config = RiskConfig(
    position_sizing_method=PositionSizingMethod.PERCENT_EQUITY,
    percent_equity=10.0,
    max_concurrent_positions=3,
    max_drawdown_pct=20.0,
    stop_loss_config=StopLossConfig(enabled=True, stop_loss_pct=5.0),
    take_profit_config=TakeProfitConfig(enabled=True, take_profit_pct=15.0)
)

manager = RiskManager(default_risk_config=risk_config)

# Simulate trading
portfolio_equity = 100000.0
cash = 100000.0
positions = {}

manager.update_equity("strategy1", portfolio_equity)

# Signal: Buy AAPL
size = manager.calculate_position_size(
    strategy_id="strategy1",
    symbol="AAPL",
    signal_strength=1.0,
    current_price=150.0,
    available_capital=cash,
    portfolio_equity=portfolio_equity,
    num_positions=len(positions)
)

if size > 0:
    cost = size * 150.0
    cash -= cost
    positions["AAPL"] = {"quantity": size, "entry": 150.0}
    
    manager.on_position_opened(
        strategy_id="strategy1",
        symbol="AAPL",
        entry_price=150.0,
        quantity=size,
        side="buy"
    )
    print(f"Opened AAPL: {size:.2f} shares @ $150")

# Price update
exit_reason = manager.check_stops_and_targets("strategy1", "AAPL", 145.0)
if exit_reason:
    print(f"Exit triggered: {exit_reason}")
    manager.on_position_closed("strategy1", "AAPL")
```

## Documentation

- **Full API**: `backtester/risk/README.md`
- **Integration Guide**: `RISK_MANAGEMENT_INTEGRATION.md`
- **Implementation Summary**: `RISK_MANAGEMENT_SUMMARY.md`
- **Examples**: `examples/risk_management_demo.py`

## Key Features

✅ Multiple position sizing methods (Fixed, Percent, Kelly)
✅ Stop-loss (fixed and trailing) and take-profit
✅ Per-trade limits (capital, positions)
✅ Portfolio-level limits (drawdown)
✅ Strategy-specific configurations
✅ Comprehensive logging
✅ Full test coverage

# Backtester Engine

A comprehensive event-driven backtesting engine for trading strategies with support for multiple strategies, realistic order execution, transaction costs, and slippage modeling.

## Features

### Core Architecture

- **Event-Driven Design**: Market data events, strategy signals, order execution, and fill processing
- **Flexible Portfolio Management**: 
  - Shared portfolio mode (multiple strategies trading from one account)
  - Isolated portfolio mode (each strategy has its own capital allocation)
- **Realistic Order Execution**:
  - Market and limit orders
  - Configurable latency simulation
  - Partial fill simulation
  - Slippage modeling (fixed or volatility-based)
  - Transaction cost modeling

### Components

#### 1. Events (`events.py`)
- `MarketDataEvent`: OHLCV bar data
- `SignalEvent`: Strategy trading signals
- `OrderEvent`: Order placement
- `FillEvent`: Order execution confirmation

#### 2. Orders (`order.py`)
- Order types: Market, Limit
- Order sides: Buy, Sell
- Order status tracking
- Partial fill support

#### 3. Portfolio (`portfolio.py`)
- Position tracking with average price calculation
- Cash management
- Realized and unrealized P&L calculation
- Per-strategy allocation tracking
- Trade history logging
- Equity curve recording

#### 4. Cost Models (`cost_model.py`)
- **Commission**: Per-trade fees + percentage-based commission
- **Slippage**: 
  - Fixed percentage slippage
  - Volatility-based slippage

#### 5. Fill Model (`fill_model.py`)
- Realistic order fill simulation
- Limit order conditional filling
- Latency simulation
- Partial fill probability
- Slippage and commission application

#### 6. Engine (`engine.py`)
- Event queue management
- Strategy registration
- Historical data iteration
- Event routing and processing
- Results aggregation

## Usage

### Basic Single Strategy Backtest

```python
from backtester.data import DataManager
from backtester.engine import BacktestEngine, EngineConfig
from backtester.strategy import BaseStrategy

# Fetch data
dm = DataManager()
data = dm.get_data("GC=F", start="2023-01-01", end="2023-12-31")

# Configure engine
config = EngineConfig(
    initial_capital=100000,
    commission_pct=0.001,
    per_trade_fee=2.0,
    fixed_slippage_pct=0.0005
)

# Create engine and register strategy
engine = BacktestEngine(config)
strategy = MyStrategy("my_strategy")
engine.register_strategy("my_strategy", strategy)

# Run backtest
results = engine.run(data, symbols=["GC=F"])

# Access results
print(results['summary'])
trades_df = results['trades']
equity_df = results['equity_curve']
```

### Multi-Strategy Shared Portfolio

```python
config = EngineConfig(
    initial_capital=100000,
    portfolio_mode="shared",  # All strategies share one portfolio
    commission_pct=0.001
)

engine = BacktestEngine(config)
engine.register_strategy("strategy1", Strategy1("strategy1"))
engine.register_strategy("strategy2", Strategy2("strategy2"))

results = engine.run(data, symbols=["GC=F"])
```

### Multi-Strategy Isolated Portfolios

```python
config = EngineConfig(
    initial_capital=100000,
    portfolio_mode="isolated",  # Each strategy has its own portfolio
    strategy_allocations={
        "strategy1": 40000,
        "strategy2": 40000,
        "strategy3": 20000
    },
    commission_pct=0.001
)

engine = BacktestEngine(config)
engine.register_strategy("strategy1", Strategy1("strategy1"))
engine.register_strategy("strategy2", Strategy2("strategy2"))
engine.register_strategy("strategy3", Strategy3("strategy3"))

results = engine.run(data, symbols=["GC=F"])

# Access per-strategy results
for portfolio_id, portfolio_data in results['portfolios'].items():
    print(f"{portfolio_id}: {portfolio_data['summary']}")
```

## Configuration Options

### EngineConfig Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `initial_capital` | float | 100000.0 | Starting capital |
| `portfolio_mode` | str | "shared" | "shared" or "isolated" |
| `strategy_allocations` | dict | {} | Capital per strategy (isolated mode) |
| `per_trade_fee` | float | 0.0 | Fixed cost per trade |
| `commission_pct` | float | 0.001 | Commission as percentage of trade value |
| `min_commission` | float | 1.0 | Minimum commission per trade |
| `slippage_model` | str | "fixed" | "fixed" or "volatility" |
| `fixed_slippage_pct` | float | 0.0001 | Fixed slippage percentage |
| `volatility_multiplier` | float | 0.5 | Multiplier for volatility-based slippage |
| `latency_ms` | int | 0 | Simulated order latency in milliseconds |
| `partial_fill_prob` | float | 0.0 | Probability of partial fill (0.0-1.0) |
| `partial_fill_min_pct` | float | 0.5 | Minimum fill percentage when partial |
| `record_equity_frequency` | int | 1 | Record equity every N bars |

## Creating a Strategy

Inherit from `BaseStrategy` and implement the required methods:

```python
from backtester.strategy import BaseStrategy
from backtester.engine.events import MarketDataEvent, SignalEvent, OrderEvent
import uuid

class MyStrategy(BaseStrategy):
    def __init__(self, strategy_id: str):
        super().__init__(strategy_id)
        self.position = 0
    
    def on_market_data(self, event: MarketDataEvent):
        # Generate signal based on market data
        if should_buy():
            return SignalEvent(
                timestamp=event.timestamp,
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                signal_type="BUY",
                strength=1.0
            )
        return None
    
    def on_signal(self, event: SignalEvent):
        # Convert signal to order
        if event.signal_type == "BUY":
            return OrderEvent(
                timestamp=event.timestamp,
                order_id=str(uuid.uuid4()),
                strategy_id=self.strategy_id,
                symbol=event.symbol,
                order_type="market",
                side="buy",
                quantity=10
            )
        return None
    
    def on_fill(self, event: FillEvent):
        # Update internal state after fill
        if event.side == "buy":
            self.position += event.quantity
        else:
            self.position -= event.quantity
```

## Results Format

The `run()` method returns a dictionary with:

### Shared Portfolio Mode
```python
{
    'config': EngineConfig,
    'summary': {
        'initial_capital': float,
        'final_equity': float,
        'total_pnl': float,
        'total_return_pct': float,
        'realized_pnl': float,
        'unrealized_pnl': float,
        'num_trades': int
    },
    'trades': pd.DataFrame,  # Trade history
    'equity_curve': pd.DataFrame  # Equity over time
}
```

### Isolated Portfolio Mode
```python
{
    'config': EngineConfig,
    'summary': {
        'portfolio_mode': 'isolated',
        'num_strategies': int,
        'total_initial_capital': float,
        'total_equity': float,
        'total_pnl': float,
        'total_return_pct': float
    },
    'portfolios': {
        'strategy_id': {
            'summary': {...},
            'trades': pd.DataFrame,
            'equity_curve': pd.DataFrame
        }
    },
    'trades': pd.DataFrame  # Combined trades
}
```

## Example Strategies

See `examples/sample_strategies.py` for reference implementations:

- `SimpleMovingAverageCrossover`: Classic MA crossover strategy
- `MomentumStrategy`: Momentum-based trading
- `BuyAndHoldStrategy`: Passive buy-and-hold

## Running the Demo

```bash
cd examples
python backtest_demo.py
```

This will demonstrate:
1. Single strategy backtest
2. Multi-strategy with shared portfolio
3. Multi-strategy with isolated portfolios
4. Cost/slippage impact comparison

## Testing

Run the test suite:

```bash
pytest tests/test_engine.py -v
```

Tests cover:
- Order creation and management
- Cost and slippage calculations
- Portfolio position tracking
- Fill model behavior
- Engine execution flow
- Multi-strategy scenarios

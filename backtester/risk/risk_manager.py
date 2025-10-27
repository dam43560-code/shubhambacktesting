from typing import Dict, Optional, List
from datetime import datetime
import logging

from .config import RiskConfig, StrategyRiskConfig
from .position_sizer import create_position_sizer, PositionSizer
from .stop_loss import StopLossManager

logger = logging.getLogger(__name__)


class RiskManager:
    def __init__(
        self,
        default_risk_config: Optional[RiskConfig] = None,
        strategy_risk_configs: Optional[Dict[str, StrategyRiskConfig]] = None
    ):
        self.default_risk_config = default_risk_config or RiskConfig()
        self.strategy_risk_configs = strategy_risk_configs or {}
        
        self.position_sizers: Dict[str, PositionSizer] = {}
        self.stop_loss_managers: Dict[str, StopLossManager] = {}
        
        self._initialize_strategy_components()
        
        self.peak_equity: Dict[str, float] = {}
        self.current_drawdown_pct: Dict[str, float] = {}
        self.trades_blocked: Dict[str, bool] = {}
        
        logger.info("RiskManager initialized")
    
    def _initialize_strategy_components(self):
        if self.default_risk_config.enabled:
            self._setup_strategy_components("__default__", self.default_risk_config)
        
        for strategy_id, strategy_config in self.strategy_risk_configs.items():
            if strategy_config.risk_config.enabled:
                self._setup_strategy_components(strategy_id, strategy_config.risk_config)
    
    def _setup_strategy_components(self, strategy_id: str, risk_config: RiskConfig):
        self.position_sizers[strategy_id] = create_position_sizer(
            risk_config.position_sizing_method,
            **risk_config.get_position_sizer_kwargs()
        )
        
        self.stop_loss_managers[strategy_id] = StopLossManager(
            stop_loss_config=risk_config.stop_loss_config,
            take_profit_config=risk_config.take_profit_config
        )
        
        logger.debug(f"Setup risk components for strategy: {strategy_id}")
    
    def get_risk_config(self, strategy_id: str) -> RiskConfig:
        if strategy_id in self.strategy_risk_configs:
            return self.strategy_risk_configs[strategy_id].risk_config
        return self.default_risk_config
    
    def get_position_sizer(self, strategy_id: str) -> PositionSizer:
        if strategy_id in self.position_sizers:
            return self.position_sizers[strategy_id]
        return self.position_sizers.get("__default__")
    
    def get_stop_loss_manager(self, strategy_id: str) -> StopLossManager:
        if strategy_id in self.stop_loss_managers:
            return self.stop_loss_managers[strategy_id]
        return self.stop_loss_managers.get("__default__")
    
    def calculate_position_size(
        self,
        strategy_id: str,
        symbol: str,
        signal_strength: float,
        current_price: float,
        available_capital: float,
        portfolio_equity: float,
        num_positions: int,
        metadata: Optional[Dict] = None
    ) -> float:
        risk_config = self.get_risk_config(strategy_id)
        
        if not risk_config.enabled:
            return 0.0
        
        if self.is_trading_blocked(strategy_id):
            logger.warning(f"Trading blocked for {strategy_id} due to risk limits")
            return 0.0
        
        if risk_config.max_concurrent_positions:
            if num_positions >= risk_config.max_concurrent_positions:
                logger.warning(
                    f"Max concurrent positions ({risk_config.max_concurrent_positions}) "
                    f"reached for {strategy_id}"
                )
                return 0.0
        
        position_sizer = self.get_position_sizer(strategy_id)
        
        raw_size = position_sizer.calculate_position_size(
            symbol=symbol,
            signal_strength=abs(signal_strength),
            current_price=current_price,
            available_capital=available_capital,
            portfolio_equity=portfolio_equity,
            metadata=metadata
        )
        
        adjusted_size = self._apply_position_limits(
            raw_size,
            current_price,
            available_capital,
            portfolio_equity,
            risk_config
        )
        
        logger.debug(
            f"Position sizing for {strategy_id}:{symbol}: "
            f"raw={raw_size:.2f}, adjusted={adjusted_size:.2f}, "
            f"price={current_price:.2f}"
        )
        
        return adjusted_size
    
    def _apply_position_limits(
        self,
        quantity: float,
        current_price: float,
        available_capital: float,
        portfolio_equity: float,
        risk_config: RiskConfig
    ) -> float:
        adjusted = quantity
        
        if risk_config.max_position_size:
            adjusted = min(adjusted, risk_config.max_position_size)
        
        if adjusted < risk_config.min_position_size:
            logger.debug(f"Position size {adjusted:.2f} below minimum {risk_config.min_position_size}")
            return 0.0
        
        position_value = adjusted * current_price
        
        if risk_config.max_capital_per_trade:
            if position_value > risk_config.max_capital_per_trade:
                adjusted = risk_config.max_capital_per_trade / current_price
                logger.debug(f"Reduced position due to max_capital_per_trade")
        
        if risk_config.max_capital_per_trade_pct:
            max_capital = portfolio_equity * (risk_config.max_capital_per_trade_pct / 100.0)
            if position_value > max_capital:
                adjusted = max_capital / current_price
                logger.debug(f"Reduced position due to max_capital_per_trade_pct")
        
        if adjusted * current_price > available_capital:
            adjusted = available_capital / current_price
            logger.debug(f"Reduced position due to available capital")
        
        return max(0.0, adjusted)
    
    def on_position_opened(
        self,
        strategy_id: str,
        symbol: str,
        entry_price: float,
        quantity: float,
        side: str,
        custom_stop_loss_pct: Optional[float] = None,
        custom_take_profit_pct: Optional[float] = None
    ):
        stop_loss_manager = self.get_stop_loss_manager(strategy_id)
        
        stop_loss_manager.add_position(
            symbol=symbol,
            strategy_id=strategy_id,
            entry_price=entry_price,
            quantity=quantity,
            side=side,
            custom_stop_loss_pct=custom_stop_loss_pct,
            custom_take_profit_pct=custom_take_profit_pct
        )
    
    def on_position_closed(self, strategy_id: str, symbol: str):
        stop_loss_manager = self.get_stop_loss_manager(strategy_id)
        stop_loss_manager.remove_position(symbol, strategy_id)
    
    def check_stops_and_targets(
        self,
        strategy_id: str,
        symbol: str,
        current_price: float
    ) -> Optional[str]:
        stop_loss_manager = self.get_stop_loss_manager(strategy_id)
        
        return stop_loss_manager.update_and_check(
            symbol=symbol,
            strategy_id=strategy_id,
            current_price=current_price
        )
    
    def get_all_exit_signals(
        self,
        strategy_id: str,
        current_prices: Dict[str, float]
    ) -> List[Dict]:
        stop_loss_manager = self.get_stop_loss_manager(strategy_id)
        return stop_loss_manager.get_all_exits(current_prices)
    
    def update_equity(
        self,
        strategy_id: str,
        current_equity: float,
        timestamp: Optional[datetime] = None
    ):
        risk_config = self.get_risk_config(strategy_id)
        
        if not risk_config.max_drawdown_pct:
            return
        
        if strategy_id not in self.peak_equity:
            self.peak_equity[strategy_id] = current_equity
            self.current_drawdown_pct[strategy_id] = 0.0
            return
        
        if current_equity > self.peak_equity[strategy_id]:
            self.peak_equity[strategy_id] = current_equity
            self.current_drawdown_pct[strategy_id] = 0.0
            
            if self.trades_blocked.get(strategy_id, False):
                logger.info(f"Equity recovered for {strategy_id}, unblocking trades")
                self.trades_blocked[strategy_id] = False
        else:
            drawdown = (self.peak_equity[strategy_id] - current_equity) / self.peak_equity[strategy_id]
            self.current_drawdown_pct[strategy_id] = drawdown * 100
            
            if drawdown * 100 >= risk_config.max_drawdown_pct:
                if not self.trades_blocked.get(strategy_id, False):
                    logger.warning(
                        f"Max drawdown ({risk_config.max_drawdown_pct}%) exceeded for {strategy_id}: "
                        f"current drawdown {drawdown * 100:.2f}%. Blocking new trades."
                    )
                    self.trades_blocked[strategy_id] = True
    
    def is_trading_blocked(self, strategy_id: str) -> bool:
        return self.trades_blocked.get(strategy_id, False)
    
    def get_drawdown_info(self, strategy_id: str) -> Dict:
        return {
            'peak_equity': self.peak_equity.get(strategy_id, 0.0),
            'current_drawdown_pct': self.current_drawdown_pct.get(strategy_id, 0.0),
            'trading_blocked': self.is_trading_blocked(strategy_id)
        }
    
    def reset(self, strategy_id: Optional[str] = None):
        if strategy_id:
            self.peak_equity.pop(strategy_id, None)
            self.current_drawdown_pct.pop(strategy_id, None)
            self.trades_blocked.pop(strategy_id, None)
        else:
            self.peak_equity.clear()
            self.current_drawdown_pct.clear()
            self.trades_blocked.clear()
        
        logger.info(f"Reset risk manager state for {strategy_id or 'all strategies'}")

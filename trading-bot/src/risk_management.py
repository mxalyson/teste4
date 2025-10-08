import logging
from typing import Dict, Tuple
import numpy as np

logger = logging.getLogger(__name__)

class RiskManager:
    def __init__(self, config: dict):
        self.config = config
        self.trading_config = config['trading']
    
    def validate_trade(self, signal: Dict, current_positions: Dict, balance: float) -> Tuple[bool, str]:
        """Validate if trade should be executed based on risk rules"""
        try:
            symbol = signal['symbol']
            
            # Check max open trades per symbol
            if self._exceeds_max_trades_per_symbol(symbol, current_positions):
                return False, f"Max trades per symbol reached for {symbol}"
            
            # Check max total open trades
            if self._exceeds_max_total_trades(current_positions):
                return False, "Max total open trades reached"
            
            # Check minimum confidence
            if signal['confidence'] < 0.6:
                return False, f"Confidence too low: {signal['confidence']}"
            
            # Check position size vs balance
            position_value = balance * signal['position_size']
            if position_value < 10:  # Minimum $10 position
                return False, "Position size too small"
            
            # Check risk/reward ratio
            risk_reward = self._calculate_risk_reward_ratio(signal)
            if risk_reward < 1.5:
                return False, f"Risk/reward ratio too low: {risk_reward}"
            
            return True, "Trade validated"
            
        except Exception as e:
            logger.error(f"Error validating trade: {e}")
            return False, f"Validation error: {e}"
    
    def _exceeds_max_trades_per_symbol(self, symbol: str, positions: Dict) -> bool:
        """Check if max trades per symbol is exceeded"""
        symbol_trades = sum(1 for pos_symbol in positions.keys() if pos_symbol == symbol)
        return symbol_trades >= self.trading_config['max_open_trades_per_symbol']
    
    def _exceeds_max_total_trades(self, positions: Dict) -> bool:
        """Check if max total trades is exceeded"""
        return len(positions) >= self.trading_config['max_total_open_trades']
    
    def _calculate_risk_reward_ratio(self, signal: Dict) -> float:
        """Calculate risk/reward ratio for a trade"""
        try:
            entry_price = signal['current_price']
            tp_price = signal['take_profit']
            sl_price = signal['stop_loss']
            
            if signal['signal'] == 'buy':
                risk = entry_price - sl_price
                reward = tp_price - entry_price
            else:  # sell
                risk = sl_price - entry_price
                reward = entry_price - tp_price
            
            if risk <= 0:
                return 0
            
            return reward / risk
            
        except Exception as e:
            logger.error(f"Error calculating risk/reward: {e}")
            return 0
    
    def calculate_position_size(self, balance: float, entry_price: float, 
                              stop_loss: float, risk_per_trade: float = None) -> float:
        """Calculate position size based on risk parameters"""
        try:
            if risk_per_trade is None:
                risk_per_trade = self.trading_config['position_size_pct'] / 100
            
            # Calculate risk amount
            risk_amount = balance * risk_per_trade
            
            # Calculate price risk
            price_risk = abs(entry_price - stop_loss)
            
            if price_risk <= 0:
                return 0
            
            # Calculate position size
            position_size = risk_amount / price_risk
            
            return position_size
            
        except Exception as e:
            logger.error(f"Error calculating position size: {e}")
            return 0
    
    def calculate_dynamic_sl_tp(self, signal_type: str, entry_price: float, 
                              atr: float, atr_multiplier: float = 2) -> Tuple[float, float]:
        """Calculate dynamic stop loss and take profit based on ATR"""
        try:
            if signal_type == 'buy':
                stop_loss = entry_price - (atr * atr_multiplier)
                take_profit = entry_price + (atr * atr_multiplier * 2)  # 1:2 risk/reward
            else:  # sell
                stop_loss = entry_price + (atr * atr_multiplier)
                take_profit = entry_price - (atr * atr_multiplier * 2)
            
            return take_profit, stop_loss
            
        except Exception as e:
            logger.error(f"Error calculating dynamic SL/TP: {e}")
            # Fallback to fixed percentages
            if signal_type == 'buy':
                return (entry_price * 1.03, entry_price * 0.985)
            else:
                return (entry_price * 0.97, entry_price * 1.015)
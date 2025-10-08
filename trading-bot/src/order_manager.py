import asyncio
import logging
from typing import Dict, Optional
from .exchange import BybitExchange
from .risk_management import RiskManager

logger = logging.getLogger(__name__)

class OrderManager:
    def __init__(self, exchange: BybitExchange, risk_manager: RiskManager, config: dict):
        self.exchange = exchange
        self.risk_manager = risk_manager
        self.config = config
        self.active_orders = {}
    
    async def execute_trade(self, signal: Dict) -> bool:
        """Execute a trade based on signal"""
        try:
            symbol = signal['symbol']
            
            # Get current balance
            balance = await self.exchange.get_balance()
            if balance <= 0:
                logger.error("Insufficient balance")
                return False
            
            # Get current positions
            positions = await self.exchange.get_positions()
            
            # Validate trade
            is_valid, reason = self.risk_manager.validate_trade(signal, positions, balance)
            if not is_valid:
                logger.info(f"Trade not executed: {reason}")
                return False
            
            # Calculate final position size
            position_size_usd = balance * signal['position_size']
            position_size = position_size_usd / signal['current_price']
            
            # Round position size according to symbol requirements
            position_size = self._round_position_size(symbol, position_size)
            
            if position_size <= 0:
                logger.error("Invalid position size")
                return False
            
            # Execute order
            side = "Buy" if signal['signal'] == 'buy' else "Sell"
            
            logger.info(f"Executing {side} order for {position_size} {symbol} "
                       f"at {signal['current_price']}, TP: {signal['take_profit']}, "
                       f"SL: {signal['stop_loss']}")
            
            order_result = await self.exchange.place_order(
                symbol=symbol,
                side=side,
                qty=position_size,
                take_profit=signal['take_profit'],
                stop_loss=signal['stop_loss']
            )
            
            if order_result:
                self.active_orders[symbol] = {
                    'order_id': order_result.get('orderId'),
                    'side': side,
                    'qty': position_size,
                    'entry_price': signal['current_price'],
                    'tp_price': signal['take_profit'],
                    'sl_price': signal['stop_loss'],
                    'timestamp': signal['timestamp']
                }
                logger.info(f"Order executed successfully: {order_result}")
                return True
            else:
                logger.error("Failed to execute order")
                return False
                
        except Exception as e:
            logger.error(f"Error executing trade for {signal['symbol']}: {e}")
            return False
    
    async def close_position(self, symbol: str) -> bool:
        """Close position for a symbol"""
        try:
            logger.info(f"Closing position for {symbol}")
            result = await self.exchange.close_position(symbol)
            
            if result and symbol in self.active_orders:
                del self.active_orders[symbol]
            
            return result
            
        except Exception as e:
            logger.error(f"Error closing position for {symbol}: {e}")
            return False
    
    async def close_all_positions(self) -> bool:
        """Close all open positions"""
        try:
            positions = await self.exchange.get_positions()
            results = []
            
            for symbol in positions.keys():
                result = await self.close_position(symbol)
                results.append(result)
                await asyncio.sleep(0.1)  # Rate limiting
            
            return all(results)
            
        except Exception as e:
            logger.error(f"Error closing all positions: {e}")
            return False
    
    async def monitor_positions(self):
        """Monitor open positions and manage risk"""
        try:
            positions = await self.exchange.get_positions()
            
            for symbol, position in positions.items():
                # Check if position needs adjustment (trailing stop, etc.)
                await self._manage_position_risk(symbol, position)
                
        except Exception as e:
            logger.error(f"Error monitoring positions: {e}")
    
    async def _manage_position_risk(self, symbol: str, position: Dict):
        """Manage risk for individual position"""
        # Implement trailing stops, position adjustments, etc.
        # This is a placeholder for advanced risk management features
        pass
    
    def _round_position_size(self, symbol: str, size: float) -> float:
        """Round position size according to symbol requirements"""
        # Bybit has specific lot size requirements
        # This is a simplified version - should be adjusted per symbol
        if "BTC" in symbol:
            # BTC usually has 0.001 increment
            return round(size, 3)
        elif "ETH" in symbol:
            # ETH usually has 0.01 increment
            return round(size, 2)
        else:
            # Other symbols
            return round(size, 1)
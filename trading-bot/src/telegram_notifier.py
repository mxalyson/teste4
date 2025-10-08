import logging
from telegram import Bot
from telegram.error import TelegramError
import asyncio
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class TelegramNotifier:
    def __init__(self, config: dict):
        self.config = config
        self.telegram_config = config.get('telegram', {})
        self.enabled = self.telegram_config.get('enabled', False)
        self.bot = None
        self.chat_id = None
        
        if self.enabled:
            self._initialize_bot()
    
    def _initialize_bot(self):
        """Initialize Telegram bot"""
        try:
            token = self.telegram_config.get('bot_token')
            self.chat_id = self.telegram_config.get('chat_id')
            
            if token and self.chat_id:
                self.bot = Bot(token=token)
                logger.info("Telegram bot initialized successfully")
            else:
                logger.warning("Telegram token or chat ID not provided")
                self.enabled = False
                
        except Exception as e:
            logger.error(f"Failed to initialize Telegram bot: {e}")
            self.enabled = False
    
    async def send_message(self, message: str):
        """Send message via Telegram"""
        if not self.enabled or not self.bot:
            return
        
        try:
            await self.bot.send_message(chat_id=self.chat_id, text=message)
            logger.debug("Telegram message sent successfully")
        except TelegramError as e:
            logger.error(f"Failed to send Telegram message: {e}")
        except Exception as e:
            logger.error(f"Unexpected error sending Telegram message: {e}")
    
    async def notify_trade_opened(self, signal: Dict, order_info: Dict):
        """Notify when a trade is opened"""
        message = (
            "🚀 TRADE OPENED\n"
            f"Symbol: {signal['symbol']}\n"
            f"Direction: {signal['signal'].upper()}\n"
            f"Entry: ${signal['current_price']:.2f}\n"
            f"Size: {order_info['qty']:.4f}\n"
            f"TP: ${signal['take_profit']:.2f}\n"
            f"SL: ${signal['stop_loss']:.2f}\n"
            f"Confidence: {signal['confidence']:.1%}\n"
            f"Reasons: {', '.join(signal['reasons'])}"
        )
        await self.send_message(message)
    
    async def notify_trade_closed(self, symbol: str, pnl: float = None):
        """Notify when a trade is closed"""
        message = f"📊 TRADE CLOSED\nSymbol: {symbol}"
        if pnl is not None:
            pnl_text = "PROFIT" if pnl > 0 else "LOSS"
            message += f"\nResult: {pnl_text} ${abs(pnl):.2f}"
        
        await self.send_message(message)
    
    async def notify_error(self, error_msg: str):
        """Notify about errors"""
        message = f"❌ ERROR\n{error_msg}"
        await self.send_message(message)
    
    async def notify_status(self, status_info: Dict):
        """Send status update"""
        message = (
            "📈 BOT STATUS\n"
            f"Balance: ${status_info.get('balance', 0):.2f}\n"
            f"Active Trades: {status_info.get('active_trades', 0)}\n"
            f"Total PnL: ${status_info.get('total_pnl', 0):.2f}"
        )
        await self.send_message(message)
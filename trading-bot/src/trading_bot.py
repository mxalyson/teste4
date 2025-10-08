import asyncio
import signal
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from src.exchange import BybitExchange
from src.strategy import TradingStrategy
from src.risk_management import RiskManager
from src.order_manager import OrderManager
from src.telegram_notifier import TelegramNotifier
from src.backtester import Backtester

logger = logging.getLogger(__name__)

class TradingBot:
    def __init__(self, config: dict):
        self.config = config
        self.running = False
        
        # Initialize components
        self.exchange = BybitExchange(config)
        self.strategy = TradingStrategy(config)
        self.risk_manager = RiskManager(config)
        self.order_manager = OrderManager(self.exchange, self.risk_manager, config)
        self.telegram = TelegramNotifier(config)
        self.backtester = Backtester(config)
        
        # Scheduler for periodic tasks
        self.scheduler = AsyncIOScheduler()
        
        # Trading state
        self.last_analysis = {}
        self.active_signals = {}
    
    async def initialize(self):
        """Initialize the trading bot components"""
        try:
            # Initialize exchange connection
            await self.exchange.initialize()
        
            # Start WebSocket connections (commented out for now)
            for symbol in self.config['trading']['symbols']:
                # await self.exchange.start_websocket(symbol, self._handle_websocket_message)
                pass
        
            # Schedule periodic tasks
            self._schedule_tasks()
            
            # Start the scheduler
            self.scheduler.start()
         
            # Send startup notification
            await self.telegram.send_message("🤖 Trading Bot Started Successfully")
        
            logger.info("Trading bot initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize trading bot: {e}")
            await self.telegram.notify_error(f"Initialization failed: {e}")
            raise

    async def place_order(self, symbol, side, amount, price=None, order_type='market'):
        """
        Abre uma ordem na exchange e registra logs detalhados.
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            logger.info(f"Tentando abrir ordem: {side.upper()} {amount} {symbol} @ {price if price else 'Market'}")
            
            if order_type == 'market':
                order = await self.exchange.create_order(symbol, 'market', side, amount)
            else:
                order = await self.exchange.create_order(symbol, 'limit', side, amount, price)
            
            logger.info(f"Ordem enviada com sucesso: {order}")
            return order

        except Exception as e:
            logger.error(f"Erro ao enviar ordem: {e}")
            return None

    def _schedule_tasks(self):
        """Schedule periodic tasks"""
        # Analyze markets every 5 minutes
        self.scheduler.add_job(
            self.analyze_markets,
            'interval',
            minutes=5,
            id='market_analysis'
        )
        
        # Monitor positions every minute
        self.scheduler.add_job(
            self.monitor_positions,
            'interval',
            minutes=1,
            id='position_monitoring'
        )
        
        # Send status update every hour
        self.scheduler.add_job(
            self.send_status_update,
            'interval',
            hours=1,
            id='status_update'
        )
        
        # Daily cleanup at midnight
        self.scheduler.add_job(
            self.daily_cleanup,
            'cron',
            hour=0,
            minute=0,
            id='daily_cleanup'
        )

    async def analyze_markets(self):
        """Analyze all markets and timeframes"""
        try:
            logger.info("Starting market analysis...")
            
            for symbol in self.config['trading']['symbols']:
                for timeframe in self.config['trading']['timeframes']:
                    # Get OHLCV data
                    df = await self.exchange.get_klines(symbol, timeframe, limit=100)
                    
                    if df.empty:
                        logger.warning(f"No data for {symbol} {timeframe}")
                        continue
                    
                    # Analyze symbol
                    signal = await self.strategy.analyze_symbol(symbol, timeframe, df)
                    
                    if signal['signal'] != 'hold':
                        logger.info(f"Signal for {symbol} {timeframe}: {signal['signal']} "
                                  f"(confidence: {signal['confidence']:.1%})")
                        
                        # Store signal for consensus analysis
                        if symbol not in self.active_signals:
                            self.active_signals[symbol] = []
                        
                        self.active_signals[symbol].append(signal)
            
            # Check for consensus signals
            await self._check_consensus_signals()
            
            self.last_analysis = datetime.now()
            
        except Exception as e:
            logger.error(f"Error in market analysis: {e}")
            await self.telegram.notify_error(f"Market analysis error: {e}")
    
    async def _check_consensus_signals(self):
        """Check for consensus across timeframes"""
        try:
            for symbol, signals in self.active_signals.items():
                if len(signals) < 2:  # Need at least 2 confirming timeframes
                    continue
                
                # Filter high-confidence signals
                strong_signals = [s for s in signals if s['confidence'] > 0.7]
                
                if len(strong_signals) >= 2:
                    # Check if signals agree on direction
                    directions = [s['signal'] for s in strong_signals]
                    if all(d == 'buy' for d in directions):
                        await self._execute_consensus_trade(symbol, 'buy', strong_signals)
                    elif all(d == 'sell' for d in directions):
                        await self._execute_consensus_trade(symbol, 'sell', strong_signals)
                
                # Clear signals after processing
                self.active_signals[symbol] = []
                
        except Exception as e:
            logger.error(f"Error checking consensus signals: {e}")
    
    async def _execute_consensus_trade(self, symbol: str, direction: str, signals: list):
        """Execute trade based on consensus signals"""
        try:
            # Use the strongest signal for entry parameters
            strongest_signal = max(signals, key=lambda x: x['confidence'])
            
            # Execute trade
            success = await self.order_manager.execute_trade(strongest_signal)
            
            if success:
                await self.telegram.notify_trade_opened(strongest_signal, 
                                                      self.order_manager.active_orders.get(symbol, {}))
            else:
                logger.warning(f"Failed to execute {direction} trade for {symbol}")
                
        except Exception as e:
            logger.error(f"Error executing consensus trade for {symbol}: {e}")
    
    async def monitor_positions(self):
        """Monitor open positions and manage risk"""
        try:
            await self.order_manager.monitor_positions()
            
            # Check for position changes
            current_positions = await self.exchange.get_positions()
            
            # Here you can implement additional risk management logic
            # such as trailing stops, position adjustments, etc.
            
        except Exception as e:
            logger.error(f"Error monitoring positions: {e}")
    
    async def send_status_update(self):
        """Send status update via Telegram"""
        try:
            balance = await self.exchange.get_balance()
            positions = await self.exchange.get_positions()
            
            status_info = {
                'balance': balance,
                'active_trades': len(positions),
                'total_pnl': sum(pos['unrealised_pnl'] for pos in positions.values())
            }
            
            await self.telegram.notify_status(status_info)
            
        except Exception as e:
            logger.error(f"Error sending status update: {e}")
    
    async def daily_cleanup(self):
        """Perform daily cleanup tasks"""
        try:
            logger.info("Running daily cleanup...")
            
            # Cancel any stale orders
            # Implement order cleanup logic here
            
            # Update trading statistics
            # Implement statistics tracking here
            
        except Exception as e:
            logger.error(f"Error in daily cleanup: {e}")
    
    async def _handle_websocket_message(self, message):
        """Handle WebSocket messages"""
        try:
            # Process real-time data updates
            if 'topic' in message and 'kline' in message['topic']:
                # Handle kline updates
                pass
                
        except Exception as e:
            logger.error(f"Error handling WebSocket message: {e}")

    async def close(self):
        """Fecha a sessão do exchange corretamente"""
        if hasattr(self.exchange, "close"):
           await self.exchange.close()
           print("INFO: Exchange session closed.")

    async def run_backtest(self, historical_data: Dict):
        """Run backtest with historical data"""
        try:
            logger.info("Starting backtest...")
            
            for symbol, data in historical_data.items():
                await self.backtester.run_backtest(symbol, data)
            
            report = self.backtester.generate_report()
            logger.info(f"Backtest completed:\n{report}")
            
            return self.backtester.results
            
        except Exception as e:
            logger.error(f"Error running backtest: {e}")
            return {}
    
    async def run(self):
        """Start the trading bot"""
        try:
            await self.initialize()  # inicializa bot e exchange
            self.running = True

            logger.info("Trading bot is running. Press Ctrl+C to stop.")
            
            # Keep the bot running
            while self.running:
                await asyncio.sleep(1)

        except Exception as e:
            logger.error(f"Error running trading bot: {e}")
            await self.shutdown()

    async def shutdown(self):
        """Stop the trading bot cleanly"""
        try:
            self.running = False

            # Para o scheduler
            if self.scheduler:
                self.scheduler.shutdown(wait=False)
                print("Scheduler stopped.")

            # Fecha a exchange (sessão ccxt async)
            if self.exchange:
                await self.exchange.close()
                print("Exchange closed.")

            # Notificação de encerramento
            if self.telegram:
                await self.telegram.send_message("🛑 Trading Bot Stopped")

            print("Trading bot stopped successfully")

        except Exception as e:
            print(f"Error stopping trading bot: {e}")
    
    def handle_signal(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down...")
        asyncio.create_task(self.shutdown())


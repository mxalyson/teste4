"""
Main runner for the Bybit Trading Bot
"""
import asyncio
import logging
import signal
import json
import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.trading_bot import TradingBot

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def main():
    """Main entry point for the trading bot"""
    try:
        # Load configuration
        config_path = os.path.join(os.path.dirname(__file__), "..", "config", "config.json")
        
        if not os.path.exists(config_path):
            logger.error(f"Config file not found: {config_path}")
            logger.info("Please create config/config.json from config/config.example.json")
            return
        
        with open(config_path) as f:
            config = json.load(f)

        logger.info("Starting Bybit Trading Bot...")
        logger.info(f"Paper Trading: {config['trading']['paper_trading']}")
        logger.info(f"Testnet: {config['bybit']['testnet']}")
        
        bot = TradingBot(config)
        
        # Create event for shutdown control
        stop_event = asyncio.Event()

        # Function to capture exit signals
        def shutdown_signal(*_):
            logger.info("Received shutdown signal, stopping bot...")
            stop_event.set()

        # Register CTRL+C and termination signals
        loop = asyncio.get_running_loop()
        try:
            loop.add_signal_handler(signal.SIGINT, shutdown_signal)
            loop.add_signal_handler(signal.SIGTERM, shutdown_signal)
        except NotImplementedError:
            # Windows doesn't support add_signal_handler
            logger.info("Signal handlers not available on this platform")
            pass

        # Start the bot in a task
        bot_task = asyncio.create_task(bot.run())
        
        # Wait until shutdown is called
        await stop_event.wait()
        
        # Shutdown the bot
        await bot.shutdown()
        
        # Cancel the bot task
        bot_task.cancel()
        try:
            await bot_task
        except asyncio.CancelledError:
            pass
            
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Error in main: {e}", exc_info=True)
    finally:
        logger.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())

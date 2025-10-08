import asyncio
import logging
from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime
import ccxt.async_support as ccxt
import time

logger = logging.getLogger(__name__)

class BybitExchange:
    def __init__(self, config: dict):
        self.config = config
        self.testnet = config['bybit']['testnet']
        self.paper_trading = config['trading']['paper_trading']
        
        # Initialize CCXT exchange
        exchange_config = {
            'apiKey': config['bybit']['api_key'],
            'secret': config['bybit']['api_secret'],
            'sandbox': self.testnet,
            'options': {
                'defaultType': 'linear'
            }
        }
        
        self.exchange = ccxt.bybit(exchange_config)
        self.exchange.enableRateLimit = True
        
        # Trading state
        self.positions = {}
        self.balance = None
        self.symbols_info = {}
        
    async def initialize(self):
        """Initialize exchange connection and set leverage"""
        try:
            # Load markets
            await self.exchange.load_markets()
            
            # Set leverage for all symbols
            for symbol in self.config['trading']['symbols']:
                await self.set_leverage(symbol, self.config['trading']['leverage'])
            
            # Get initial balance
            await self.get_balance()
            
            logger.info("Bybit exchange initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize exchange: {e}")
            raise

    async def start_websocket(self, symbols: list, callback):
        """
        Inicia WebSocket para receber dados de mercado em tempo real
        """
        try:
            self.logger.info(f"Starting WebSocket for symbols: {symbols}")
            
            if self.paper_trading:
                self.logger.info("Paper trading mode - WebSocket simulation enabled")
                # Para paper trading, podemos simular dados ou usar WebSocket de teste
            else:
                self.logger.info("Live trading mode - WebSocket would be connected here")
                # Em produção, conectaria ao WebSocket real da Bybit
                
        except Exception as e:
            self.logger.error(f"Error starting WebSocket: {e}")
            raise

    async def set_leverage(self, symbol: str, leverage: int):
        """Set leverage for a symbol"""
        try:
            if not self.paper_trading:
                # CCXT doesn't directly support leverage setting for Bybit
                # We'll handle this in order placement
                logger.info(f"Leverage {leverage}x will be used for {symbol}")
            else:
                logger.info(f"Paper trading - leverage {leverage}x set for {symbol}")
                
        except Exception as e:
            logger.error(f"Failed to set leverage for {symbol}: {e}")
    
    async def get_balance(self) -> float:
        """Get available USDT balance"""
        try:
            balance = await self.exchange.fetch_balance()
            if 'USDT' in balance['total']:
                self.balance = float(balance['total']['USDT'])
                return self.balance
            else:
                logger.error("USDT balance not found")
                return 0.0
        except Exception as e:
            logger.error(f"Error getting balance: {e}")
            return 0.0
    
    async def get_klines(self, symbol: str, interval: str, limit: int = 100) -> pd.DataFrame:
        """Get OHLCV data"""
        try:
            # Map interval to CCXT format
            interval_map = {
                '15m': '15m',
                '1h': '1h', 
                '2h': '2h',
                '4h': '4h'
            }
            
            ccxt_interval = interval_map.get(interval, interval)
            ohlcv = await self.exchange.fetch_ohlcv(symbol, ccxt_interval, limit=limit)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            # Convert to numeric
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = pd.to_numeric(df[col])
                
            return df
            
        except Exception as e:
            logger.error(f"Error getting klines for {symbol}: {e}")
            return pd.DataFrame()
    
    async def place_order(self, symbol: str, side: str, qty: float, 
                         take_profit: float = None, stop_loss: float = None) -> Dict:
        """Place a market order with TP/SL"""
        try:
            if self.paper_trading:
                logger.info(f"PAPER TRADE: {side} {qty} {symbol} at market, TP: {take_profit}, SL: {stop_loss}")
                return {"id": "paper_trade", "status": "filled", "symbol": symbol}
            
            order_params = {
                'symbol': symbol,
                'type': 'market',
                'side': side,
                'amount': qty,
                'params': {
                    'leverage': self.config['trading']['leverage']
                }
            }
            
            # Add TP/SL if provided
            if take_profit:
                order_params['params']['takeProfit'] = take_profit
            if stop_loss:
                order_params['params']['stopLoss'] = stop_loss
            
            order = await self.exchange.create_order(**order_params)
            
            logger.info(f"Order placed: {side} {qty} {symbol} - {order['id']}")
            return order
                
        except Exception as e:
            logger.error(f"Error placing order for {symbol}: {e}")
            return {}
    
    async def close_position(self, symbol: str) -> bool:
        """Close position for a symbol"""
        try:
            if self.paper_trading:
                logger.info(f"PAPER TRADE: Closing position for {symbol}")
                return True
            
            # Fetch current position
            positions = await self.exchange.fetch_positions([symbol])
            for position in positions:
                if position['symbol'] == symbol and position['contracts'] > 0:
                    # Create opposite order to close
                    side = 'sell' if position['side'] == 'long' else 'buy'
                    order = await self.exchange.create_order(
                        symbol=symbol,
                        type='market',
                        side=side,
                        amount=position['contracts'],
                        params={'reduceOnly': True}
                    )
                    logger.info(f"Position closed for {symbol}: {order['id']}")
                    return True
            
            logger.info(f"No position found to close for {symbol}")
            return True
                
        except Exception as e:
            logger.error(f"Error closing position for {symbol}: {e}")
            return False
    
    async def get_positions(self) -> Dict:
        """Get current positions"""
        try:
            positions = {}
            for symbol in self.config['trading']['symbols']:
                try:
                    symbol_positions = await self.exchange.fetch_positions([symbol])
                    for pos in symbol_positions:
                        if pos['contracts'] and float(pos['contracts']) > 0:
                            positions[symbol] = {
                                'side': pos['side'],
                                'size': float(pos['contracts']),
                                'entry_price': float(pos['entryPrice']),
                                'liq_price': float(pos['liquidationPrice']) if pos['liquidationPrice'] else None,
                                'unrealised_pnl': float(pos['unrealizedPnl'])
                            }
                except Exception as e:
                    logger.debug(f"No position for {symbol}: {e}")
                    continue
            
            self.positions = positions
            return positions
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return {}
    
    async def close(self):
        """Close exchange connection"""
        try:
            await self.exchange.close()
            logger.info("Exchange connection closed")
        except Exception as e:
            logger.error(f"Error closing exchange: {e}")
    
    async def cleanup(self):
        """Cleanup exchange connection"""
        await self.close()

# Alternative implementation using requests for REST API
import requests
import hmac
import hashlib
import time
import json

class BybitRESTClient:
    def __init__(self, config: dict):
        self.config = config
        self.testnet = config['bybit']['testnet']
        self.base_url = "https://api-testnet.bybit.com" if self.testnet else "https://api.bybit.com"
        self.api_key = config['bybit']['api_key']
        self.api_secret = config['bybit']['api_secret']
    
    def _generate_signature(self, params: dict) -> str:
        """Generate HMAC signature for Bybit API"""
        param_str = "&".join([f"{k}={v}" for k, v in sorted(params.items())])
        return hmac.new(
            bytes(self.api_secret, "utf-8"),
            bytes(param_str, "utf-8"),
            hashlib.sha256
        ).hexdigest()
    
    def _request(self, method: str, endpoint: str, params: dict = None) -> dict:
        """Make authenticated request to Bybit API"""
        try:
            url = f"{self.base_url}{endpoint}"
            timestamp = str(int(time.time() * 1000))
            
            if params is None:
                params = {}
            
            params.update({
                'api_key': self.api_key,
                'timestamp': timestamp,
                'recv_window': '5000'
            })
            
            signature = self._generate_signature(params)
            params['sign'] = signature
            
            if method.upper() == 'GET':
                response = requests.get(url, params=params, timeout=10)
            else:
                response = requests.post(url, data=params, timeout=10)
            
            return response.json()
            
        except Exception as e:
            logger.error(f"API request error: {e}")
            return {}
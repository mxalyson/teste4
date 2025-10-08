import pandas as pd
import numpy as np
import ta
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)

class TechnicalIndicators:
    def __init__(self, config: dict):
        self.config = config
        self.strategy_config = config['strategy']
    
    def calculate_all_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators"""
        try:
            # EMAs
            df['ema_fast'] = ta.trend.EMAIndicator(df['close'], window=self.strategy_config['ema_fast']).ema_indicator()
            df['ema_medium'] = ta.trend.EMAIndicator(df['close'], window=self.strategy_config['ema_medium']).ema_indicator()
            df['ema_slow'] = ta.trend.EMAIndicator(df['close'], window=self.strategy_config['ema_slow']).ema_indicator()
            
            # RSI
            df['rsi'] = ta.momentum.RSIIndicator(df['close'], window=self.strategy_config['rsi_period']).rsi()
            
            # MACD
            macd = ta.trend.MACD(df['close'], 
                               window_slow=self.strategy_config['macd_slow'],
                               window_fast=self.strategy_config['macd_fast'],
                               window_sign=self.strategy_config['macd_signal'])
            df['macd'] = macd.macd()
            df['macd_signal'] = macd.macd_signal()
            df['macd_histogram'] = macd.macd_diff()
            
            # ATR
            df['atr'] = ta.volatility.AverageTrueRange(
                df['high'], df['low'], df['close'], 
                window=self.strategy_config['atr_period']
            ).average_true_range()
            
            # Volume indicators
            df['volume_sma'] = df['volume'].rolling(window=20).mean()
            df['volume_ratio'] = df['volume'] / df['volume_sma']
            
            return df
            
        except Exception as e:
            logger.error(f"Error calculating indicators: {e}")
            return df
    
    def get_trading_signals(self, df: pd.DataFrame) -> Dict:
        """Generate trading signals from indicators"""
        try:
            if len(df) < 50:
                return {}
            
            current = df.iloc[-1]
            prev = df.iloc[-2]
            
            signals = {
                'ema_fast_slow_cross': self._check_ema_cross(current, prev),
                'rsi_signal': self._check_rsi(current),
                'macd_signal': self._check_macd(current, prev),
                'volume_signal': self._check_volume(current),
                'trend_strength': self._check_trend_strength(df)
            }
            
            return signals
            
        except Exception as e:
            logger.error(f"Error generating signals: {e}")
            return {}
    
    def _check_ema_cross(self, current: pd.Series, prev: pd.Series) -> str:
        """Check EMA crossover signals"""
        try:
            # Fast EMA above medium and slow EMAs
            if (current['ema_fast'] > current['ema_medium'] and 
                current['ema_fast'] > current['ema_slow'] and
                not (prev['ema_fast'] > prev['ema_medium'] and prev['ema_fast'] > prev['ema_slow'])):
                return 'bullish_cross'
            
            # Fast EMA below medium and slow EMAs
            elif (current['ema_fast'] < current['ema_medium'] and 
                  current['ema_fast'] < current['ema_slow'] and
                  not (prev['ema_fast'] < prev['ema_medium'] and prev['ema_fast'] < prev['ema_slow'])):
                return 'bearish_cross'
            
            return 'neutral'
        except Exception as e:
            logger.error(f"Error checking EMA cross: {e}")
            return 'neutral'
    
    def _check_rsi(self, current: pd.Series) -> str:
        """Check RSI signals"""
        try:
            rsi = current['rsi']
            if rsi > self.strategy_config['rsi_overbought']:
                return 'overbought'
            elif rsi < self.strategy_config['rsi_oversold']:
                return 'oversold'
            elif 40 <= rsi <= 60:
                return 'neutral'
            elif rsi > 60:
                return 'bullish'
            else:
                return 'bearish'
        except Exception as e:
            logger.error(f"Error checking RSI: {e}")
            return 'neutral'
    
    def _check_macd(self, current: pd.Series, prev: pd.Series) -> str:
        """Check MACD signals"""
        try:
            # MACD crossover
            if (current['macd'] > current['macd_signal'] and 
                prev['macd'] <= prev['macd_signal']):
                return 'bullish_cross'
            elif (current['macd'] < current['macd_signal'] and 
                  prev['macd'] >= prev['macd_signal']):
                return 'bearish_cross'
            
            # MACD direction
            elif current['macd'] > current['macd_signal']:
                return 'bullish'
            else:
                return 'bearish'
        except Exception as e:
            logger.error(f"Error checking MACD: {e}")
            return 'neutral'
    
    def _check_volume(self, current: pd.Series) -> str:
        """Check volume signals"""
        try:
            if current['volume_ratio'] > 1.5:
                return 'high_volume'
            elif current['volume_ratio'] < 0.5:
                return 'low_volume'
            else:
                return 'normal_volume'
        except Exception as e:
            logger.error(f"Error checking volume: {e}")
            return 'normal_volume'
    
    def _check_trend_strength(self, df: pd.DataFrame) -> str:
        """Check overall trend strength"""
        try:
            # Use EMA alignment to determine trend strength
            ema_fast = df['ema_fast'].iloc[-1]
            ema_medium = df['ema_medium'].iloc[-1]
            ema_slow = df['ema_slow'].iloc[-1]
            
            if ema_fast > ema_medium > ema_slow:
                return 'strong_bullish'
            elif ema_fast < ema_medium < ema_slow:
                return 'strong_bearish'
            elif ema_fast > ema_slow:
                return 'weak_bullish'
            else:
                return 'weak_bearish'
        except Exception as e:
            logger.error(f"Error checking trend strength: {e}")
            return 'neutral'
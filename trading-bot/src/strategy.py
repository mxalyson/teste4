import pandas as pd
from typing import Dict, List, Optional, Tuple
import logging
from .pattern_detector import PatternDetector
from .technical_indicators import TechnicalIndicators

logger = logging.getLogger(__name__)

class TradingStrategy:
    def __init__(self, config: dict):
        self.config = config
        self.pattern_detector = PatternDetector()
        self.technical_indicators = TechnicalIndicators(config)
        self.trading_config = config['trading']
    
    async def analyze_symbol(self, symbol: str, timeframe: str, df: pd.DataFrame) -> Dict:
        """Analyze symbol and generate trading signal"""
        try:
            if len(df) < 50:
                return {'signal': 'hold', 'confidence': 0}
            
            # Calculate indicators
            df_with_indicators = self.technical_indicators.calculate_all_indicators(df.copy())
            
            # Get pattern detection
            patterns = self.pattern_detector.run_detection(df_with_indicators)
            
            # Get technical signals
            tech_signals = self.technical_indicators.get_trading_signals(df_with_indicators)
            
            # Generate final signal
            signal = self._generate_final_signal(
                symbol, timeframe, df_with_indicators, patterns, tech_signals
            )
            
            return signal
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol} {timeframe}: {e}")
            return {'signal': 'hold', 'confidence': 0}
    
    def _generate_final_signal(self, symbol: str, timeframe: str, df: pd.DataFrame, 
                             patterns: Dict, tech_signals: Dict) -> Dict:
        """Generate final trading signal with confidence score"""
        try:
            current = df.iloc[-1]
            confidence = 0
            signal_type = 'hold'
            reason = []
            
            # Pattern-based signals
            pattern_signal, pattern_confidence = self._evaluate_patterns(patterns, current)
            if pattern_signal != 'hold':
                confidence += pattern_confidence
                reason.append(f"Pattern: {pattern_signal}")
            
            # Technical indicator signals
            tech_signal, tech_confidence = self._evaluate_technical_signals(tech_signals)
            if tech_signal != 'hold':
                confidence += tech_confidence
                reason.append(f"Technical: {tech_signal}")
            
            # Volume confirmation
            volume_confirm = self._check_volume_confirmation(tech_signals, current)
            if volume_confirm:
                confidence += 0.1
                reason.append("Volume confirmation")
            
            # Trend alignment
            trend_confirm = self._check_trend_alignment(tech_signals, patterns)
            if trend_confirm:
                confidence += 0.1
                reason.append("Trend alignment")
            
            # Determine final signal
            if confidence >= 0.6:  # Minimum confidence threshold
                if pattern_signal == 'buy' or (tech_signal == 'buy' and confidence >= 0.7):
                    signal_type = 'buy'
                elif pattern_signal == 'sell' or (tech_signal == 'sell' and confidence >= 0.7):
                    signal_type = 'sell'
            
            # Calculate position size based on confidence
            position_size = self._calculate_position_size(confidence)
            
            # Calculate TP/SL based on ATR
            atr_multiplier_tp = self.trading_config['default_tp_pct'] / 100
            atr_multiplier_sl = self.trading_config['default_sl_pct'] / 100
            
            tp_price = current['close'] * (1 + atr_multiplier_tp) if signal_type == 'buy' else current['close'] * (1 - atr_multiplier_tp)
            sl_price = current['close'] * (1 - atr_multiplier_sl) if signal_type == 'buy' else current['close'] * (1 + atr_multiplier_sl)
            
            return {
                'symbol': symbol,
                'timeframe': timeframe,
                'signal': signal_type,
                'confidence': min(confidence, 1.0),
                'current_price': current['close'],
                'take_profit': tp_price,
                'stop_loss': sl_price,
                'position_size': position_size,
                'reasons': reason,
                'timestamp': pd.Timestamp.now()
            }
            
        except Exception as e:
            logger.error(f"Error generating final signal: {e}")
            return {'signal': 'hold', 'confidence': 0}
    
    def _evaluate_patterns(self, patterns: Dict, current: pd.Series) -> Tuple[str, float]:
        """Evaluate pattern signals"""
        signal = 'hold'
        confidence = 0
        
        for pattern_name, pattern_data in patterns.items():
            if not pattern_data:
                continue
                
            if pattern_name == 'head_shoulders':
                if pattern_data['direction'] == 'bearish' and current['close'] <= pattern_data['breakout_price']:
                    signal = 'sell'
                    confidence = pattern_data['strength']
                elif pattern_data['direction'] == 'bullish' and current['close'] >= pattern_data['breakout_price']:
                    signal = 'buy'
                    confidence = pattern_data['strength']
            
            elif pattern_name == 'double_top_bottom':
                if pattern_data['direction'] == 'bearish' and current['close'] <= pattern_data['breakout_price']:
                    signal = 'sell'
                    confidence = pattern_data['strength']
                elif pattern_data['direction'] == 'bullish' and current['close'] >= pattern_data['breakout_price']:
                    signal = 'buy'
                    confidence = pattern_data['strength']
            
            elif pattern_name == 'triangle':
                if pattern_data['direction'] == 'bullish' and current['close'] >= pattern_data['breakout_price']:
                    signal = 'buy'
                    confidence = pattern_data['strength']
                elif pattern_data['direction'] == 'bearish' and current['close'] <= pattern_data['breakout_price']:
                    signal = 'sell'
                    confidence = pattern_data['strength']
        
        return signal, confidence
    
    def _evaluate_technical_signals(self, tech_signals: Dict) -> Tuple[str, float]:
        """Evaluate technical indicator signals"""
        buy_signals = 0
        sell_signals = 0
        total_weight = 0
        
        signals_weights = {
            'ema_fast_slow_cross': 0.3,
            'macd_signal': 0.3,
            'rsi_signal': 0.2,
            'trend_strength': 0.2
        }
        
        for signal_name, weight in signals_weights.items():
            signal_value = tech_signals.get(signal_name, 'neutral')
            
            if signal_value in ['bullish_cross', 'bullish', 'oversold']:
                buy_signals += weight
            elif signal_value in ['bearish_cross', 'bearish', 'overbought']:
                sell_signals += weight
            
            total_weight += weight
        
        if buy_signals > sell_signals and buy_signals > 0.4:
            return 'buy', buy_signals
        elif sell_signals > buy_signals and sell_signals > 0.4:
            return 'sell', sell_signals
        else:
            return 'hold', 0
    
    def _check_volume_confirmation(self, tech_signals: Dict, current: pd.Series) -> bool:
        """Check volume confirmation for signals"""
        return tech_signals.get('volume_signal') == 'high_volume'
    
    def _check_trend_alignment(self, tech_signals: Dict, patterns: Dict) -> bool:
        """Check if multiple timeframes align"""
        trend = tech_signals.get('trend_strength', 'neutral')
        return trend in ['strong_bullish', 'strong_bearish']
    
    def _calculate_position_size(self, confidence: float) -> float:
        """Calculate position size based on confidence"""
        base_size = self.trading_config['position_size_pct'] / 100
        # Adjust size based on confidence
        adjusted_size = base_size * min(confidence, 1.0)
        return max(adjusted_size, 0.01)  # Minimum 1% position size
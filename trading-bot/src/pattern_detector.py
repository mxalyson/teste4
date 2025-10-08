import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from scipy.signal import argrelextrema
import logging

logger = logging.getLogger(__name__)

class PatternDetector:
    def __init__(self, window: int = 5):
        self.window = window
    
    def detect_swing_points(self, high: pd.Series, low: pd.Series) -> Tuple[List[int], List[int]]:
        """Detect swing highs and lows"""
        try:
            # Find local maxima and minima
            high_idx = argrelextrema(high.values, np.greater, order=self.window)[0]
            low_idx = argrelextrema(low.values, np.less, order=self.window)[0]
            
            return high_idx.tolist(), low_idx.tolist()
        except Exception as e:
            logger.error(f"Error detecting swing points: {e}")
            return [], []
    
    def detect_head_shoulders(self, high: pd.Series, low: pd.Series, close: pd.Series) -> Dict:
        """Detect Head and Shoulders pattern"""
        try:
            high_idx, low_idx = self.detect_swing_points(high, low)
            
            if len(high_idx) < 5:
                return {}
            
            patterns = []
            for i in range(2, len(high_idx) - 2):
                left_shoulder = high_idx[i-2]
                head = high_idx[i]
                right_shoulder = high_idx[i+2]
                
                # Check if head is higher than shoulders
                if (high.iloc[head] > high.iloc[left_shoulder] and 
                    high.iloc[head] > high.iloc[right_shoulder]):
                    
                    # Check neckline
                    neckline_start = low_idx[i-1] if i-1 < len(low_idx) else None
                    neckline_end = low_idx[i+1] if i+1 < len(low_idx) else None
                    
                    if neckline_start and neckline_end:
                        neckline_slope = (low.iloc[neckline_end] - low.iloc[neckline_start]) / (neckline_end - neckline_start)
                        
                        patterns.append({
                            'pattern': 'head_shoulders',
                            'type': 'reversal',
                            'direction': 'bearish',
                            'strength': 0.7,
                            'breakout_price': low.iloc[neckline_end],
                            'target': low.iloc[neckline_end] - (high.iloc[head] - low.iloc[neckline_end]),
                            'stop_loss': high.iloc[head]
                        })
            
            return patterns[0] if patterns else {}
        except Exception as e:
            logger.error(f"Error detecting H&S pattern: {e}")
            return {}
    
    def detect_double_top_bottom(self, high: pd.Series, low: pd.Series, close: pd.Series) -> Dict:
        """Detect Double Top/Bottom patterns"""
        try:
            high_idx, low_idx = self.detect_swing_points(high, low)
            
            if len(high_idx) < 3 or len(low_idx) < 2:
                return {}
            
            patterns = []
            
            # Double Top
            for i in range(1, len(high_idx) - 1):
                first_top = high_idx[i-1]
                second_top = high_idx[i]
                valley = low_idx[i-1] if i-1 < len(low_idx) else None
                
                if valley and abs(high.iloc[first_top] - high.iloc[second_top]) / high.iloc[first_top] < 0.02:
                    patterns.append({
                        'pattern': 'double_top',
                        'type': 'reversal',
                        'direction': 'bearish',
                        'strength': 0.6,
                        'breakout_price': low.iloc[valley],
                        'target': low.iloc[valley] - (high.iloc[first_top] - low.iloc[valley]),
                        'stop_loss': high.iloc[first_top]
                    })
            
            # Double Bottom
            for i in range(1, len(low_idx) - 1):
                first_bottom = low_idx[i-1]
                second_bottom = low_idx[i]
                peak = high_idx[i-1] if i-1 < len(high_idx) else None
                
                if peak and abs(low.iloc[first_bottom] - low.iloc[second_bottom]) / low.iloc[first_bottom] < 0.02:
                    patterns.append({
                        'pattern': 'double_bottom',
                        'type': 'reversal',
                        'direction': 'bullish',
                        'strength': 0.6,
                        'breakout_price': high.iloc[peak],
                        'target': high.iloc[peak] + (high.iloc[peak] - low.iloc[first_bottom]),
                        'stop_loss': low.iloc[first_bottom]
                    })
            
            return patterns[0] if patterns else {}
        except Exception as e:
            logger.error(f"Error detecting double top/bottom: {e}")
            return {}
    
    def detect_triangles(self, high: pd.Series, low: pd.Series, close: pd.Series) -> Dict:
        """Detect Triangle patterns"""
        try:
            if len(high) < 20:
                return {}
            
            # Calculate converging trendlines
            recent_highs = high.tail(10)
            recent_lows = low.tail(10)
            
            high_slope = (recent_highs.iloc[-1] - recent_highs.iloc[0]) / len(recent_highs)
            low_slope = (recent_lows.iloc[-1] - recent_lows.iloc[0]) / len(recent_lows)
            
            # Check for convergence
            if (high_slope < 0 and low_slope > 0) or (abs(high_slope) < 0.001 and abs(low_slope) < 0.001):
                direction = 'bullish' if close.iloc[-1] > close.iloc[-10] else 'bearish'
                
                return {
                    'pattern': 'triangle',
                    'type': 'continuation',
                    'direction': direction,
                    'strength': 0.5,
                    'breakout_price': high.iloc[-1] if direction == 'bullish' else low.iloc[-1],
                    'target': high.iloc[-1] + (high.iloc[-1] - low.iloc[-1]) if direction == 'bullish' else low.iloc[-1] - (high.iloc[-1] - low.iloc[-1]),
                    'stop_loss': low.iloc[-1] if direction == 'bullish' else high.iloc[-1]
                }
            
            return {}
        except Exception as e:
            logger.error(f"Error detecting triangles: {e}")
            return {}
    
    def detect_support_resistance(self, high: pd.Series, low: pd.Series, close: pd.Series) -> Tuple[float, float]:
        """Detect key support and resistance levels"""
        try:
            # Simple support/resistance detection
            recent_prices = close.tail(50)
            resistance = recent_prices.max()
            support = recent_prices.min()
            
            current_price = close.iloc[-1]
            
            # Check for breakout
            if current_price >= resistance * 0.995:
                return support, resistance, 'breakout_up'
            elif current_price <= support * 1.005:
                return support, resistance, 'breakout_down'
            else:
                return support, resistance, 'consolidation'
                
        except Exception as e:
            logger.error(f"Error detecting S/R: {e}")
            return 0, 0, 'unknown'
    
    def run_detection(self, df: pd.DataFrame) -> Dict:
        """Run all pattern detection methods"""
        try:
            if len(df) < 20:
                return {}
            
            patterns = {}
            
            # Detect patterns
            patterns['head_shoulders'] = self.detect_head_shoulders(df['high'], df['low'], df['close'])
            patterns['double_top_bottom'] = self.detect_double_top_bottom(df['high'], df['low'], df['close'])
            patterns['triangle'] = self.detect_triangles(df['high'], df['low'], df['close'])
            
            # Detect support/resistance
            support, resistance, sr_status = self.detect_support_resistance(df['high'], df['low'], df['close'])
            patterns['support_resistance'] = {
                'support': support,
                'resistance': resistance,
                'status': sr_status
            }
            
            # Filter out empty patterns
            valid_patterns = {k: v for k, v in patterns.items() if v}
            
            return valid_patterns
            
        except Exception as e:
            logger.error(f"Error in pattern detection: {e}")
            return {}
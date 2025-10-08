import pandas as pd
import numpy as np
from typing import Dict, List, Optional
import logging
from .strategy import TradingStrategy
from .risk_management import RiskManager

logger = logging.getLogger(__name__)

class Backtester:
    def __init__(self, config: dict):
        self.config = config
        self.strategy = TradingStrategy(config)
        self.risk_manager = RiskManager(config)
        self.results = {}
    
    async def run_backtest(self, symbol: str, data: Dict[str, pd.DataFrame], 
                          initial_balance: float = 10000) -> Dict:
        """Run backtest for a symbol across multiple timeframes"""
        try:
            balance = initial_balance
            positions = {}
            trades = []
            equity_curve = []
            
            # Get the longest timeframe as base
            base_timeframe = list(data.keys())[0]
            base_data = data[base_timeframe]
            
            for i in range(50, len(base_data)):
                current_time = base_data.index[i]
                current_price = base_data['close'].iloc[i]
                
                # Prepare data up to current point for all timeframes
                current_data = {}
                for tf, tf_data in data.items():
                    current_data[tf] = tf_data[tf_data.index <= current_time].tail(100)
                
                # Analyze current situation
                signals = []
                for timeframe, tf_data in current_data.items():
                    if len(tf_data) >= 50:
                        signal = await self.strategy.analyze_symbol(symbol, timeframe, tf_data)
                        signals.append(signal)
                
                # Find the strongest signal
                valid_signals = [s for s in signals if s['signal'] != 'hold']
                if valid_signals:
                    strongest_signal = max(valid_signals, key=lambda x: x['confidence'])
                    
                    # Check if we should enter a trade
                    if strongest_signal['signal'] != 'hold' and symbol not in positions:
                        # Validate trade
                        is_valid, reason = self.risk_manager.validate_trade(
                            strongest_signal, positions, balance
                        )
                        
                        if is_valid:
                            # Execute trade
                            position_size = balance * strongest_signal['position_size']
                            entry_price = strongest_signal['current_price']
                            
                            if strongest_signal['signal'] == 'buy':
                                qty = position_size / entry_price
                                positions[symbol] = {
                                    'side': 'buy',
                                    'qty': qty,
                                    'entry_price': entry_price,
                                    'tp_price': strongest_signal['take_profit'],
                                    'sl_price': strongest_signal['stop_loss'],
                                    'entry_time': current_time
                                }
                                balance -= position_size
                                
                                trades.append({
                                    'symbol': symbol,
                                    'side': 'buy',
                                    'entry_price': entry_price,
                                    'qty': qty,
                                    'entry_time': current_time,
                                    'tp_price': strongest_signal['take_profit'],
                                    'sl_price': strongest_signal['stop_loss']
                                })
                            
                            elif strongest_signal['signal'] == 'sell':
                                qty = position_size / entry_price
                                positions[symbol] = {
                                    'side': 'sell',
                                    'qty': qty,
                                    'entry_price': entry_price,
                                    'tp_price': strongest_signal['take_profit'],
                                    'sl_price': strongest_signal['stop_loss'],
                                    'entry_time': current_time
                                }
                                balance -= position_size
                                
                                trades.append({
                                    'symbol': symbol,
                                    'side': 'sell',
                                    'entry_price': entry_price,
                                    'qty': qty,
                                    'entry_time': current_time,
                                    'tp_price': strongest_signal['take_profit'],
                                    'sl_price': strongest_signal['stop_loss']
                                })
                
                # Check for exit conditions
                if symbol in positions:
                    position = positions[symbol]
                    
                    # Check TP/SL
                    if (position['side'] == 'buy' and current_price >= position['tp_price']) or \
                       (position['side'] == 'sell' and current_price <= position['tp_price']):
                        # Take profit
                        pnl = self._calculate_pnl(position, current_price, 'tp')
                        balance += position['qty'] * current_price
                        del positions[symbol]
                        
                        trades[-1].update({
                            'exit_price': current_price,
                            'exit_time': current_time,
                            'pnl': pnl,
                            'exit_reason': 'tp'
                        })
                    
                    elif (position['side'] == 'buy' and current_price <= position['sl_price']) or \
                         (position['side'] == 'sell' and current_price >= position['sl_price']):
                        # Stop loss
                        pnl = self._calculate_pnl(position, current_price, 'sl')
                        balance += position['qty'] * current_price
                        del positions[symbol]
                        
                        trades[-1].update({
                            'exit_price': current_price,
                            'exit_time': current_time,
                            'pnl': pnl,
                            'exit_reason': 'sl'
                        })
                
                # Calculate current equity
                current_equity = balance
                for pos_symbol, pos in positions.items():
                    current_equity += pos['qty'] * current_price
                
                equity_curve.append({
                    'timestamp': current_time,
                    'equity': current_equity,
                    'price': current_price
                })
            
            # Close any remaining positions at last price
            for pos_symbol, position in positions.items():
                pnl = self._calculate_pnl(position, current_price, 'close')
                balance += position['qty'] * current_price
                
                trades.append({
                    'symbol': pos_symbol,
                    'side': position['side'],
                    'entry_price': position['entry_price'],
                    'exit_price': current_price,
                    'qty': position['qty'],
                    'entry_time': position['entry_time'],
                    'exit_time': current_time,
                    'pnl': pnl,
                    'exit_reason': 'end_of_backtest'
                })
            
            # Calculate performance metrics
            metrics = self._calculate_performance_metrics(trades, initial_balance, equity_curve)
            
            self.results[symbol] = {
                'trades': trades,
                'equity_curve': equity_curve,
                'metrics': metrics
            }
            
            return self.results[symbol]
            
        except Exception as e:
            logger.error(f"Error running backtest for {symbol}: {e}")
            return {}
    
    def _calculate_pnl(self, position: Dict, exit_price: float, exit_reason: str) -> float:
        """Calculate PnL for a position"""
        if position['side'] == 'buy':
            return (exit_price - position['entry_price']) * position['qty']
        else:  # sell
            return (position['entry_price'] - exit_price) * position['qty']
    
    def _calculate_performance_metrics(self, trades: List[Dict], initial_balance: float, 
                                    equity_curve: List[Dict]) -> Dict:
        """Calculate performance metrics"""
        if not trades:
            return {}
        
        # Basic metrics
        total_trades = len(trades)
        winning_trades = len([t for t in trades if t.get('pnl', 0) > 0])
        losing_trades = len([t for t in trades if t.get('pnl', 0) < 0])
        
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # PnL metrics
        total_pnl = sum(t.get('pnl', 0) for t in trades)
        avg_win = np.mean([t['pnl'] for t in trades if t.get('pnl', 0) > 0]) if winning_trades > 0 else 0
        avg_loss = np.mean([t['pnl'] for t in trades if t.get('pnl', 0) < 0]) if losing_trades > 0 else 0
        
        # Risk/reward
        profit_factor = abs(avg_win * winning_trades) / abs(avg_loss * losing_trades) if losing_trades > 0 else float('inf')
        
        # Drawdown
        equity_values = [point['equity'] for point in equity_curve]
        running_max = np.maximum.accumulate(equity_values)
        drawdowns = (equity_values - running_max) / running_max
        max_drawdown = np.min(drawdowns) if len(drawdowns) > 0 else 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'total_return_pct': (total_pnl / initial_balance) * 100,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'max_drawdown': max_drawdown,
            'avg_trade': total_pnl / total_trades if total_trades > 0 else 0
        }
    
    def generate_report(self) -> str:
        """Generate backtest report"""
        report = "BACKTEST REPORT\n"
        report += "=" * 50 + "\n"
        
        for symbol, result in self.results.items():
            metrics = result['metrics']
            report += f"\nSYMBOL: {symbol}\n"
            report += "-" * 30 + "\n"
            report += f"Total Trades: {metrics['total_trades']}\n"
            report += f"Win Rate: {metrics['win_rate']:.1%}\n"
            report += f"Total PnL: ${metrics['total_pnl']:.2f}\n"
            report += f"Total Return: {metrics['total_return_pct']:.2f}%\n"
            report += f"Profit Factor: {metrics['profit_factor']:.2f}\n"
            report += f"Max Drawdown: {metrics['max_drawdown']:.2%}\n"
            report += f"Average Trade: ${metrics['avg_trade']:.2f}\n"
        
        return report
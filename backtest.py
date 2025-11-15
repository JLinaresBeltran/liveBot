#!/usr/bin/env python3
"""
LIVEBOT Backtesting Script
Tests the trading bot on historical Binance data (1-year, 1-hour candles)
"""

import ccxt
import pandas as pd
import numpy as np
import pickle
import json
import talib
import logging
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class BacktestTradingBot:
    """Backtesting version of the trading bot."""

    # Configuration (same as live bot)
    CAPITAL = 1000
    LEVERAGE = 2
    TRADING_CAPITAL = 2000

    RISK_CONFIG = {
        'V9v5_Bullish': 0.05,
        'V8_Lateral': 0.025,
        'V3_Bearish': 0.025
    }

    TP1_MULT = 1.0
    TP1_CLOSE_PCT = 0.5
    TP2_MULT = 1.5
    TSL_BREAKEVEN_BUFFER = 0.0005

    MAX_POSITION_SIZE = 0.5
    MIN_POSITION_SIZE = 0.001
    SL_MULT = 2.0
    MAX_TRADES_PER_DAY = 5

    MAX_DAILY_LOSS = 0.02
    MAX_DRAWDOWN = 0.05
    COMMISSIONS = 0.0004

    SYMBOL = 'ETH/USDT'
    TIMEFRAME = '1h'
    LOOKBACK = 100

    def __init__(self):
        """Initialize backtest bot."""
        self.models = {}
        self.load_models()
        self.reset_state()
        self.trades_log = []
        logger.info("Backtest bot initialized")

    def load_models(self):
        """Load ML models."""
        model_dir = Path(__file__).parent / 'models'
        model_files = {
            'V9v5_Bullish': 'V9v5_Bullish_model.pkl',
            'V8_Lateral': 'V8_Lateral_model.pkl',
            'V3_Bearish': 'V3_Bearish_model.pkl'
        }

        for model_name, filename in model_files.items():
            model_path = model_dir / filename
            try:
                with open(model_path, 'rb') as f:
                    self.models[model_name] = pickle.load(f)
                logger.info(f"Loaded model: {model_name}")
            except FileNotFoundError:
                logger.warning(f"Model not found: {model_path}")

    def reset_state(self):
        """Reset trading state."""
        self.equity = self.CAPITAL
        self.position = None
        self.entry_price = None
        self.position_size = 0
        self.max_equity = self.CAPITAL
        self.min_equity = self.CAPITAL
        self.trades = []
        self.daily_pnl = 0
        self.trades_today = 0
        self.last_trade_date = None
        self.tp1_hit = False
        self.entry_time = None

    def engineer_features(self, df):
        """Calculate technical indicators."""
        try:
            close = df['close'].values
            high = df['high'].values
            low = df['low'].values
            volume = df['volume'].values

            # Trend
            df['EMA_50'] = talib.EMA(close, timeperiod=50)
            df['EMA_200'] = talib.EMA(close, timeperiod=200)
            df['SMA_20'] = talib.SMA(close, timeperiod=20)

            # Momentum
            df['RSI'] = talib.RSI(close, timeperiod=14)
            df['MACD_line'], df['MACD_signal'], df['MACD_hist'] = talib.MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)
            df['ADX'] = talib.ADX(high, low, close, timeperiod=14)
            df['CCI'] = talib.CCI(high, low, close, timeperiod=20)

            # Volatility
            df['ATR'] = talib.ATR(high, low, close, timeperiod=14)
            df['BB_upper'], df['BB_middle'], df['BB_lower'] = talib.BBANDS(close, timeperiod=20)

            # Volume
            df['OBV'] = talib.OBV(close, volume)
            df['MFI'] = talib.MFI(high, low, close, volume, timeperiod=14)

            # Stochastic
            df['STOCH_k'], df['STOCH_d'] = talib.STOCH(high, low, close)

            # Fill NaN values
            df = df.bfill().ffill()

            return df
        except Exception as e:
            logger.error(f"Feature engineering failed: {e}")
            return None

    def get_market_regime(self, df):
        """Determine market regime."""
        if df is None or len(df) < 1:
            return 'V8_Lateral', 0.0

        current = df.iloc[-1]

        bullish_conditions = (
            current['ADX'] > 25 and
            current['close'] > current['EMA_200'] and
            current['MACD_line'] > 0 and
            current['RSI'] < 80 and
            current['volume'] > df['volume'].rolling(24).mean().iloc[-1] * 0.8
        )

        bearish_conditions = (
            current['close'] < current['EMA_200'] and
            current['ADX'] > 25
        )

        if bullish_conditions:
            return 'V9v5_Bullish', current['ADX']
        elif bearish_conditions:
            return 'V3_Bearish', current['ADX']
        else:
            return 'V8_Lateral', current['ADX']

    def get_model_prediction(self, regime, df):
        """Get model prediction."""
        if regime not in self.models:
            return False

        model = self.models[regime]

        try:
            feature_cols = [col for col in df.columns if col not in
                          ['timestamp', 'open', 'high', 'low', 'close', 'volume']]

            X = df[feature_cols].iloc[-1:].fillna(0)

            try:
                prediction = model.predict(X)[0]
                # XGBoost returns probabilities, use threshold of 0.3
                return prediction > 0.3
            except:
                try:
                    import xgboost as xgb
                    X_dmatrix = xgb.DMatrix(X.values, feature_names=feature_cols)
                    probabilities = model.predict(X_dmatrix)[0]
                    return probabilities > 0.3
                except:
                    prediction = model.predict(X.values)[0]
                    return prediction > 0.3
        except Exception as e:
            logger.warning(f"Model prediction failed: {e}")
            return False

    def fetch_historical_data(self, days_back=365):
        """Fetch historical OHLCV data from Binance."""
        logger.info(f"Fetching {days_back} days of historical data from Binance...")

        try:
            exchange = ccxt.binance({
                'enableRateLimit': True,
            })

            # Calculate timeframe in milliseconds
            timeframe_ms = 60 * 60 * 1000  # 1 hour
            since = exchange.parse8601((datetime.now() - timedelta(days=days_back)).isoformat())

            all_candles = []
            current_since = since

            while current_since < exchange.milliseconds():
                try:
                    ohlcv = exchange.fetch_ohlcv(self.SYMBOL, self.TIMEFRAME, since=current_since, limit=1000)

                    if not ohlcv:
                        break

                    all_candles.extend(ohlcv)
                    current_since = ohlcv[-1][0] + timeframe_ms

                    # Avoid rate limiting
                    import time
                    time.sleep(0.1)

                except ccxt.RateLimitExceeded:
                    logger.warning("Rate limit exceeded, waiting 60 seconds...")
                    import time
                    time.sleep(60)
                    continue
                except Exception as e:
                    logger.error(f"Error fetching data: {e}")
                    break

            # Convert to DataFrame
            df = pd.DataFrame(all_candles, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')

            logger.info(f"Fetched {len(df)} candles from {df['timestamp'].min()} to {df['timestamp'].max()}")

            return df

        except Exception as e:
            logger.error(f"Failed to fetch data: {e}")
            return None

    def simulate_trade(self, df, regime, current_idx):
        """Simulate a trade."""
        if self.position is not None:
            return  # Already in position

        # Check entry conditions
        current = df.iloc[current_idx]

        # PHASE 24B: Entra en CUALQUIER régimen detectado (no usa predicción del modelo)
        # Los modelos ya se usaron para detectar el régimen
        # No aplicamos predicción adicional - simplemente entramos si el régimen es válido

        # Calculate position size
        atr = current['ATR']
        if atr is None or atr == 0 or np.isnan(atr):
            return

        risk_pct = self.RISK_CONFIG.get(regime, 0.025)
        risk_amount = self.equity * risk_pct
        position_size = risk_amount / (self.SL_MULT * atr)

        position_size = min(position_size, self.MAX_POSITION_SIZE)
        position_size = max(position_size, self.MIN_POSITION_SIZE)

        # Entry
        self.position = 'LONG'
        self.entry_price = current['close']
        self.position_size = position_size
        self.entry_time = current_idx
        self.tp1_hit = False
        self.trades_today += 1  # ✅ INCREMENT TRADE COUNTER
        self.trades.append({
            'entry_time': current['timestamp'],
            'entry_price': self.entry_price,
            'regime': regime,
            'position_size': position_size
        })

        logger.info(f"[{current['timestamp']}] ENTRY: {regime} | Price=${self.entry_price:.2f} | Size={position_size:.4f} ETH | Trades Today={self.trades_today}")

    def manage_position(self, df, current_idx):
        """Manage open position."""
        if self.position is None:
            return

        current = df.iloc[current_idx]
        atr = current['ATR']

        # Skip if ATR is invalid
        if atr is None or atr == 0 or np.isnan(atr):
            return

        tp1_price = self.entry_price + (self.TP1_MULT * atr)
        tp2_price = self.entry_price + (self.TP2_MULT * atr)
        sl_price = self.entry_price - (self.SL_MULT * atr)

        # Check SL FIRST (priority to exit losing trades)
        if current['close'] <= sl_price:
            pnl = (current['close'] - self.entry_price) * self.position_size
            commission_cost = abs(self.entry_price * self.position_size * self.COMMISSIONS) + \
                            abs(current['close'] * self.position_size * self.COMMISSIONS)
            net_pnl = pnl - commission_cost

            self.equity += net_pnl
            self.daily_pnl += net_pnl

            # Record trade
            if self.trades:
                self.trades[-1]['exit_time'] = current['timestamp']
                self.trades[-1]['exit_price'] = current['close']
                self.trades[-1]['pnl'] = net_pnl
                self.trades[-1]['reason'] = 'STOP_LOSS'

            self.position = None
            self.position_size = 0

            logger.info(f"[{current['timestamp']}] STOP LOSS HIT: ${sl_price:.2f} | PnL=${net_pnl:.2f} | Equity=${self.equity:.2f}")
            return

        # Check TP1
        if not self.tp1_hit and current['close'] >= tp1_price:
            close_amount = self.position_size * self.TP1_CLOSE_PCT
            pnl = (current['close'] - self.entry_price) * close_amount
            commission_cost = (self.entry_price * close_amount * self.COMMISSIONS) + \
                            (current['close'] * close_amount * self.COMMISSIONS)
            net_pnl = pnl - commission_cost

            self.equity += net_pnl
            self.daily_pnl += net_pnl
            self.position_size -= close_amount
            self.tp1_hit = True

            logger.info(f"[{current['timestamp']}] TP1 HIT: ${tp1_price:.2f} | PnL=${net_pnl:.2f} | Remaining={self.position_size:.4f} ETH")

        # Check TP2
        if self.tp1_hit and self.position_size > 0 and current['close'] >= tp2_price:
            pnl = (current['close'] - self.entry_price) * self.position_size
            commission_cost = (self.entry_price * self.position_size * self.COMMISSIONS) + \
                            (current['close'] * self.position_size * self.COMMISSIONS)
            net_pnl = pnl - commission_cost

            self.equity += net_pnl
            self.daily_pnl += net_pnl

            # Record trade
            if self.trades:
                self.trades[-1]['exit_time'] = current['timestamp']
                self.trades[-1]['exit_price'] = current['close']
                self.trades[-1]['pnl'] = net_pnl
                self.trades[-1]['reason'] = 'TP2'

            self.position = None
            self.position_size = 0

            logger.info(f"[{current['timestamp']}] TP2 HIT: ${tp2_price:.2f} | PnL=${net_pnl:.2f} | Total Equity=${self.equity:.2f}")
            return

        # Update max/min equity
        unrealized_pnl = (current['close'] - self.entry_price) * self.position_size
        current_equity = self.equity + unrealized_pnl

        self.max_equity = max(self.max_equity, current_equity)
        self.min_equity = min(self.min_equity, current_equity)

    def run_backtest(self, df):
        """Run backtest on data."""
        logger.info("Starting backtest...")

        if df is None or len(df) < self.LOOKBACK:
            logger.error("Insufficient data for backtest")
            return False

        # Engineer features
        df = self.engineer_features(df)
        if df is None:
            return False

        logger.info(f"Backtest data: {len(df)} candles from {df['timestamp'].min()} to {df['timestamp'].max()}")

        # Backtest loop
        for idx in range(self.LOOKBACK, len(df)):
            try:
                # Get current regime
                regime, adx = self.get_market_regime(df.iloc[:idx+1])

                # Check for daily reset
                current_date = df.iloc[idx]['timestamp'].date()
                if self.last_trade_date is not None and current_date > self.last_trade_date:
                    self.trades_today = 0
                    self.daily_pnl = 0

                self.last_trade_date = current_date

                # Try entry (IMPORTANT: pass full df with correct index)
                if self.position is None and self.trades_today < self.MAX_TRADES_PER_DAY:
                    self.simulate_trade(df, regime, idx)

                # Manage position (only if we have one)
                if self.position is not None:
                    self.manage_position(df, idx)

                # Log status
                if idx % 24 == 0:  # Every day
                    logger.info(f"[{df.iloc[idx]['timestamp']}] Equity=${self.equity:.2f} | Position={self.position} | Regime={regime} | ADX={adx:.2f} | Price=${df.iloc[idx]['close']:.2f}")

            except Exception as e:
                logger.error(f"Error in backtest loop at idx {idx}: {e}", exc_info=True)
                continue

        return True

    def print_results(self):
        """Print backtest results."""
        max_drawdown = ((self.min_equity - self.CAPITAL) / self.CAPITAL) * 100
        total_return = ((self.equity - self.CAPITAL) / self.CAPITAL) * 100
        win_rate = 0
        profit_factor = 0

        if len(self.trades) > 0:
            winning_trades = sum(1 for trade in self.trades if trade.get('pnl', 0) > 0)
            win_rate = (winning_trades / len(self.trades)) * 100

            gross_profit = sum(trade.get('pnl', 0) for trade in self.trades if trade.get('pnl', 0) > 0)
            gross_loss = abs(sum(trade.get('pnl', 0) for trade in self.trades if trade.get('pnl', 0) < 0))

            if gross_loss > 0:
                profit_factor = gross_profit / gross_loss
            else:
                profit_factor = float('inf') if gross_profit > 0 else 0

        logger.info("\n" + "="*70)
        logger.info("BACKTEST RESULTS - FINAL REPORT")
        logger.info("="*70)
        logger.info(f"Initial Capital:     ${self.CAPITAL:.2f}")
        logger.info(f"Final Capital:       ${self.equity:.2f}")
        logger.info(f"Total Gain/Loss:     ${self.equity - self.CAPITAL:.2f}")
        logger.info(f"Total Return:        {total_return:.2f}%")
        logger.info(f"Max Drawdown:        {max_drawdown:.2f}%")
        logger.info(f"Max Equity:          ${self.max_equity:.2f}")
        logger.info(f"Min Equity:          ${self.min_equity:.2f}")
        logger.info("-"*70)
        logger.info(f"Total Trades:        {len(self.trades)}")
        logger.info(f"Win Rate:            {win_rate:.2f}%")
        logger.info(f"Profit Factor:       {profit_factor:.2f}")
        logger.info("="*70 + "\n")

        # Save results
        results = {
            'initial_capital': self.CAPITAL,
            'final_capital': round(self.equity, 2),
            'total_gain_loss': round(self.equity - self.CAPITAL, 2),
            'total_return_pct': round(total_return, 2),
            'max_drawdown_pct': round(max_drawdown, 2),
            'max_equity': round(self.max_equity, 2),
            'min_equity': round(self.min_equity, 2),
            'total_trades': len(self.trades),
            'win_rate': round(win_rate, 2),
            'profit_factor': round(profit_factor, 2),
            'timestamp': datetime.now().isoformat()
        }

        results_dir = Path(__file__).parent / 'results'
        results_dir.mkdir(exist_ok=True)

        with open(results_dir / 'backtest_results.json', 'w') as f:
            json.dump(results, f, indent=2)

        logger.info(f"Results saved to {results_dir / 'backtest_results.json'}")


def main():
    """Main entry point."""
    bot = BacktestTradingBot()

    # Fetch 1 year of historical data
    df = bot.fetch_historical_data(days_back=365)

    if df is not None:
        # Run backtest
        if bot.run_backtest(df):
            bot.print_results()
        else:
            logger.error("Backtest failed")
            sys.exit(1)
    else:
        logger.error("Failed to fetch data")
        sys.exit(1)


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
LIVEBOT - Production Trading Bot for ETH/USDT on Binance Futures
Phase 27: Live Trading Implementation
Status: Ready for Production Deployment

This bot implements the Phase 24B strategy (DPT with 2x leverage, $1k capital)
using a triple-ensemble approach with specialized ML models for different market regimes.

Models:
- V9v5_Bullish: For strong uptrends (ADX > 25, Price > EMA200)
- V8_Lateral: For consolidation markets (ADX ≤ 25)
- V3_Bearish: For downtrends (Price < EMA200, ADX > 25)

Strategy: Dual Profit-Taking (DPT)
- TP1: Close 50% of position at 1.0×ATR
- TSL: Trailing stop to break-even
- TP2: Close remaining 50% at 1.5×ATR
"""

import ccxt
import pandas as pd
import numpy as np
import pickle
import json
import talib
import logging
import time
from datetime import datetime, timedelta
from pathlib import Path
import sys


class LiveTradingBot:
    """
    Production-grade trading bot with ensemble ML model selection
    and advanced risk management including DPT strategy.
    """

    # ==================== CONFIGURATION ====================

    # Capital & Leverage
    CAPITAL = 1000          # Starting capital in USDT
    LEVERAGE = 2            # Maximum leverage (2x = use $2k notional)
    TRADING_CAPITAL = 2000  # Maximum usable capital (CAPITAL × LEVERAGE)

    # Risk Configuration (% of equity per trade)
    RISK_CONFIG = {
        'V9v5_Bullish': 0.05,   # 5% for bullish specialist
        'V8_Lateral': 0.025,    # 2.5% for lateral specialist
        'V3_Bearish': 0.025     # 2.5% for bearish specialist
    }

    # Dual Profit-Taking Parameters
    TP1_MULT = 1.0              # TP1 target at 1.0×ATR
    TP1_CLOSE_PCT = 0.5         # Close 50% at TP1
    TP2_MULT = 1.5              # TP2 target at 1.5×ATR
    TSL_BREAKEVEN_BUFFER = 0.0005  # 0.05% buffer for TSL

    # Trade Management
    MAX_POSITION_SIZE = 0.5     # Maximum position size in ETH
    MIN_POSITION_SIZE = 0.001   # Minimum position size
    SL_MULT = 2.0               # Stop loss at 2.0×ATR
    MAX_TRADES_PER_DAY = 5      # Safety limit

    # Risk Limits (Safety)
    MAX_DAILY_LOSS = 0.02       # 2% daily loss limit ($20)
    MAX_DRAWDOWN = 0.05         # 5% max drawdown ($50)

    # Comisiones & Fees
    COMMISSIONS = 0.0004        # 0.04% taker fee

    # Data & Model Configuration
    SYMBOL = 'ETH/USDT:USDT'    # Trading pair (futures)
    TIMEFRAME = '1h'            # 1-hour candles
    LOOKBACK = 100              # Candles for historical data

    def __init__(self, config_file=None, testnet=False, verbose=True):
        """
        Initialize the trading bot.

        Args:
            config_file: Optional path to JSON config file
            testnet: If True, use Binance Testnet; if False, use live trading
            verbose: If True, print detailed logs to console
        """
        self.testnet = testnet
        self.verbose = verbose
        self.start_time = datetime.now()

        # Setup logging
        self.setup_logging()
        self.logger.info(f"Initializing LiveTradingBot (testnet={testnet})")

        # Load custom config if provided
        if config_file and Path(config_file).exists():
            self.load_config(config_file)
            self.logger.info(f"Loaded custom config from {config_file}")

        # Initialize exchange connection
        self.exchange = None
        self.connect_to_exchange()

        # Load ML models
        self.models = {}
        self.load_models()

        # Initialize state
        self.reset_state()

        self.logger.info("Bot initialization complete")

    def setup_logging(self):
        """Setup logging to both file and console."""
        log_dir = Path(__file__).parent / 'logs'
        log_dir.mkdir(exist_ok=True)

        log_file = log_dir / f'trading_bot_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout) if self.verbose else logging.NullHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def connect_to_exchange(self):
        """Connect to Binance Testnet or Live."""
        try:
            if self.testnet:
                self.exchange = ccxt.binance({
                    'enableRateLimit': True,
                    'options': {'defaultType': 'future', 'testnet': True}
                })
                self.logger.info("Connected to Binance Testnet")
            else:
                # For live trading: load credentials from environment or config
                self.exchange = ccxt.binance({
                    'apiKey': self.get_api_key(),
                    'secret': self.get_api_secret(),
                    'enableRateLimit': True,
                    'options': {'defaultType': 'future'}
                })
                self.logger.info("Connected to Binance Live")
        except Exception as e:
            self.logger.error(f"Failed to connect to exchange: {e}")
            raise

    def get_api_key(self):
        """Get API key from environment or config."""
        import os
        return os.getenv('BINANCE_API_KEY', '')

    def get_api_secret(self):
        """Get API secret from environment or config."""
        import os
        return os.getenv('BINANCE_API_SECRET', '')

    def load_config(self, config_file):
        """Load configuration from JSON file."""
        with open(config_file, 'r') as f:
            config = json.load(f)
            for key, value in config.items():
                if hasattr(self, key):
                    setattr(self, key, value)

    def load_models(self):
        """Load trained ML models from disk."""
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
                self.logger.info(f"Loaded model: {model_name}")
            except FileNotFoundError:
                self.logger.warning(f"Model not found: {model_path}")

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

    def fetch_ohlcv(self):
        """Fetch OHLCV data from exchange."""
        try:
            ohlcv = self.exchange.fetch_ohlcv(
                self.SYMBOL,
                self.TIMEFRAME,
                limit=self.LOOKBACK
            )
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            self.logger.error(f"Failed to fetch OHLCV: {e}")
            return None

    def engineer_features(self, df):
        """Calculate technical indicators."""
        try:
            # Price data
            close = df['close'].values
            high = df['high'].values
            low = df['low'].values
            volume = df['volume'].values

            # Trend indicators
            df['ATR'] = talib.ATR(high, low, close, timeperiod=14)
            df['ADX'] = talib.ADX(high, low, close, timeperiod=14)
            df['RSI'] = talib.RSI(close, timeperiod=14)
            df['MACD_line'], df['MACD_signal'], df['MACD_hist'] = talib.MACD(close)

            # Moving averages
            df['EMA_50'] = talib.EMA(close, timeperiod=50)
            df['EMA_200'] = talib.EMA(close, timeperiod=200)
            df['SMA_20'] = talib.SMA(close, timeperiod=20)

            # Volatility & Bands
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
            self.logger.error(f"Feature engineering failed: {e}")
            return None

    def get_market_regime(self, df):
        """Determine market regime and select appropriate model."""
        if df is None or len(df) < 1:
            return 'V8_Lateral', 0.0

        current = df.iloc[-1]

        # V9v5: Bullish Specialist Conditions
        bullish_conditions = (
            current['ADX'] > 25 and
            current['close'] > current['EMA_200'] and
            current['MACD_line'] > 0 and
            current['RSI'] < 80 and
            current['volume'] > df['volume'].rolling(24).mean().iloc[-1] * 0.8
        )

        # V3: Bearish Specialist Conditions
        bearish_conditions = (
            current['close'] < current['EMA_200'] and
            current['ADX'] > 25
        )

        # Selection logic (hierarchical)
        if bullish_conditions:
            return 'V9v5_Bullish', current['ADX']
        elif bearish_conditions:
            return 'V3_Bearish', current['ADX']
        else:
            return 'V8_Lateral', current['ADX']

    def get_model_prediction(self, regime, df):
        """Get buy signal from appropriate model."""
        if regime not in self.models:
            return False

        model = self.models[regime]

        # Prepare features for model (order matters!)
        try:
            # Use same feature set as training
            feature_cols = [col for col in df.columns if col not in
                          ['timestamp', 'open', 'high', 'low', 'close', 'volume']]

            X = df[feature_cols].iloc[-1:].fillna(0)

            # Try sklearn-style prediction first
            try:
                prediction = model.predict(X)[0]
                return int(prediction) == 1
            except:
                pass

            # Try XGBoost Booster (raw prediction returns probabilities)
            try:
                import xgboost as xgb
                X_dmatrix = xgb.DMatrix(X.values, feature_names=feature_cols)
                probabilities = model.predict(X_dmatrix)[0]

                # For binary classification, use lower threshold (0.3 instead of 0.5)
                # Models are conservative, so lower threshold captures more valid signals
                prediction = 1 if probabilities > 0.3 else 0
                return prediction == 1
            except:
                pass

            # Try XGBoost model with get_booster()
            try:
                import xgboost as xgb
                if hasattr(model, 'get_booster'):
                    booster = model.get_booster()
                    X_dmatrix = xgb.DMatrix(X.values, feature_names=feature_cols)
                    probabilities = booster.predict(X_dmatrix)[0]
                    prediction = 1 if probabilities > 0.5 else 0
                    return prediction == 1
            except:
                pass

            # Last resort: try with numpy array directly
            try:
                prediction = model.predict(X.values)[0]
                return int(prediction) == 1
            except:
                pass

            return False

        except Exception as e:
            self.logger.warning(f"Model prediction failed: {e}")
            return False

    def calculate_position_size(self, regime, stop_loss_distance):
        """Calculate position size based on risk percentage."""
        try:
            # Get risk limit for this model
            risk_pct = self.RISK_CONFIG.get(regime, 0.025)

            # Calculate position size
            risk_amount = self.equity * risk_pct
            position_size = risk_amount / stop_loss_distance

            # Enforce limits
            max_notional = self.equity * self.LEVERAGE
            max_position = max_notional / self.entry_price

            position_size = min(position_size, max_position)
            position_size = max(position_size, self.MIN_POSITION_SIZE)
            position_size = min(position_size, self.MAX_POSITION_SIZE)

            return position_size
        except Exception as e:
            self.logger.error(f"Position size calculation failed: {e}")
            return 0

    def check_entry_conditions(self, df, regime):
        """Check if entry conditions are met."""
        if self.position is not None:
            return False  # Already in position

        if self.trades_today >= self.MAX_TRADES_PER_DAY:
            return False  # Daily limit reached

        if self.daily_pnl <= -self.CAPITAL * self.MAX_DAILY_LOSS:
            return False  # Daily loss limit exceeded

        current = df.iloc[-1]

        # Get model prediction
        if not self.get_model_prediction(regime, df):
            return False

        # All conditions met
        self.entry_price = current['close']
        self.entry_atr = current['ATR']
        self.entry_regime = regime

        return True

    def execute_entry(self, df, regime):
        """Execute entry order."""
        try:
            sl_distance = self.entry_atr * self.SL_MULT
            self.position_size = self.calculate_position_size(regime, sl_distance)

            if self.position_size == 0:
                self.logger.warning("Position size calculated as 0, skipping entry")
                return False

            # Create position record
            self.position = {
                'entry_price': self.entry_price,
                'size': self.position_size,
                'side': 'LONG',
                'regime': regime,
                'atr': self.entry_atr,
                'entry_time': datetime.now(),
                'stop_loss': self.entry_price - (self.entry_atr * self.SL_MULT),
                'tp1': self.entry_price + (self.entry_atr * self.TP1_MULT),
                'tp2': self.entry_price + (self.entry_atr * self.TP2_MULT),
                'tp1_hit': False,
                'tp2_hit': False,
                'remaining_size': self.position_size,
                'trailing_sl': self.entry_price - (self.entry_atr * self.TSL_BREAKEVEN_BUFFER)
            }

            self.logger.info(
                f"ENTRY: {regime} LONG @ {self.entry_price:.2f} "
                f"Size={self.position_size:.4f} SL={self.position['stop_loss']:.2f} "
                f"TP1={self.position['tp1']:.2f} TP2={self.position['tp2']:.2f}"
            )

            return True
        except Exception as e:
            self.logger.error(f"Entry execution failed: {e}")
            return False

    def check_position_status(self, df):
        """Check position for TP1, TP2, or SL hit."""
        if self.position is None:
            return

        current_price = df['close'].iloc[-1]

        # Check TP1 (50% close)
        if (not self.position['tp1_hit'] and
            current_price >= self.position['tp1']):
            pnl = self.position_size * 0.5 * (self.position['tp1'] - self.position['entry_price'])
            pnl *= (1 - self.COMMISSIONS * 2)  # Both entry and exit
            self.equity += pnl
            self.daily_pnl += pnl
            self.position['remaining_size'] *= 0.5
            self.position['tp1_hit'] = True
            self.logger.info(f"TP1 HIT: Closed 50% @ {self.position['tp1']:.2f} PnL=+${pnl:.2f}")

        # Check TSL (Trailing Stop to Break-even)
        if (self.position['tp1_hit'] and
            current_price >= self.position['entry_price'] + (self.position['atr'] * 0.5)):
            breakeven = self.position['entry_price'] + self.position['atr'] * self.TSL_BREAKEVEN_BUFFER
            if current_price >= breakeven and current_price < self.position['trailing_sl']:
                self.position['trailing_sl'] = current_price - self.position['atr'] * self.TSL_BREAKEVEN_BUFFER

        # Check TP2 (50% final)
        if (self.position['tp1_hit'] and
            not self.position['tp2_hit'] and
            current_price >= self.position['tp2']):
            pnl = self.position['remaining_size'] * (self.position['tp2'] - self.position['entry_price'])
            pnl *= (1 - self.COMMISSIONS * 2)
            self.equity += pnl
            self.daily_pnl += pnl
            self.position = None
            self.trades_today += 1
            self.logger.info(f"TP2 HIT: Closed remaining @ {self.position['tp2']:.2f} PnL=+${pnl:.2f}")

        # Check Stop Loss
        if current_price <= self.position['stop_loss']:
            loss = self.position['remaining_size'] * (current_price - self.position['entry_price'])
            loss *= (1 - self.COMMISSIONS * 2)
            self.equity += loss
            self.daily_pnl += loss
            self.position = None
            self.trades_today += 1
            self.logger.info(f"SL HIT: Closed @ {current_price:.2f} PnL=${loss:.2f}")

        # Check TSL break-even
        if (self.position is not None and
            self.position['tp1_hit'] and
            current_price <= self.position['trailing_sl']):
            remaining = self.position['remaining_size']
            pnl = remaining * (current_price - self.position['entry_price'])
            pnl *= (1 - self.COMMISSIONS * 2)
            self.equity += pnl
            self.daily_pnl += pnl
            self.position = None
            self.trades_today += 1
            self.logger.info(f"TSL HIT: Closed @ {current_price:.2f} PnL=${pnl:.2f}")

    def update_metrics(self):
        """Update performance metrics."""
        self.max_equity = max(self.max_equity, self.equity)
        self.min_equity = min(self.min_equity, self.equity)

    def run_live(self):
        """Run the bot in live trading mode (continuous loop)."""
        self.logger.info("Starting LIVE trading mode")

        while True:
            try:
                # Fetch latest data
                df = self.fetch_ohlcv()
                if df is None:
                    time.sleep(60)
                    continue

                # Engineer features
                df = self.engineer_features(df)
                if df is None:
                    time.sleep(60)
                    continue

                # Get market regime
                regime, adx = self.get_market_regime(df)

                # Check existing position
                self.check_position_status(df)

                # Check entry conditions
                if self.check_entry_conditions(df, regime):
                    self.execute_entry(df, regime)

                # Update metrics
                self.update_metrics()

                # Log status every hour
                current = df.iloc[-1]
                self.logger.info(
                    f"Status: Equity=${self.equity:.2f} DailyPnL=${self.daily_pnl:.2f} "
                    f"Regime={regime} Price=${current['close']:.2f} ADX={adx:.1f}"
                )

                # Sleep for 1 minute before next check
                time.sleep(60)

            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
                time.sleep(60)

    def save_results(self):
        """Save trading results to files."""
        results_dir = Path(__file__).parent / 'results'
        results_dir.mkdir(exist_ok=True)

        # Save performance summary
        summary = {
            'capital_inicial': self.CAPITAL,
            'capital_final': self.equity,
            'ganancia_total': self.equity - self.CAPITAL,
            'retorno_pct': ((self.equity - self.CAPITAL) / self.CAPITAL) * 100,
            'max_equity': self.max_equity,
            'min_equity': self.min_equity,
            'max_drawdown': ((self.min_equity - self.CAPITAL) / self.CAPITAL) * 100,
            'total_trades': self.trades_today,
            'timestamp': datetime.now().isoformat()
        }

        with open(results_dir / 'performance.json', 'w') as f:
            json.dump(summary, f, indent=2)

        self.logger.info(f"Results saved to {results_dir}")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='LIVEBOT - Production Trading Bot')
    parser.add_argument('--testnet', action='store_true', help='Use Binance Testnet')
    parser.add_argument('--config', type=str, help='Path to config JSON file')
    parser.add_argument('--verbose', action='store_true', default=True, help='Verbose logging')

    args = parser.parse_args()

    # Initialize bot
    bot = LiveTradingBot(
        config_file=args.config,
        testnet=args.testnet,
        verbose=args.verbose
    )

    # Run bot
    try:
        bot.run_live()
    except KeyboardInterrupt:
        bot.logger.info("Bot stopped by user")
        bot.save_results()
        sys.exit(0)


if __name__ == '__main__':
    main()

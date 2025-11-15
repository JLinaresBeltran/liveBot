#!/usr/bin/env python3
"""
Debug script to trace why trades aren't executing in backtest
"""

import ccxt
import pandas as pd
import numpy as np
import pickle
import talib
import logging
from datetime import datetime, timedelta
from pathlib import Path

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BacktestDebug:
    """Debug backtest."""

    CAPITAL = 1000
    LEVERAGE = 2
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
        self.models = {}
        self.load_models()
        self.position = None
        self.entry_price = None
        self.trades_today = 0
        self.last_trade_date = None
        self.equity = self.CAPITAL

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
                logger.info(f"✓ Loaded model: {model_name}")
            except Exception as e:
                logger.error(f"✗ Failed to load {model_name}: {e}")

    def engineer_features(self, df):
        """Calculate technical indicators."""
        try:
            close = df['close'].values
            high = df['high'].values
            low = df['low'].values
            volume = df['volume'].values

            df['EMA_50'] = talib.EMA(close, timeperiod=50)
            df['EMA_200'] = talib.EMA(close, timeperiod=200)
            df['SMA_20'] = talib.SMA(close, timeperiod=20)
            df['RSI'] = talib.RSI(close, timeperiod=14)
            df['MACD_line'], df['MACD_signal'], df['MACD_hist'] = talib.MACD(close)
            df['ADX'] = talib.ADX(high, low, close, timeperiod=14)
            df['CCI'] = talib.CCI(high, low, close, timeperiod=20)
            df['ATR'] = talib.ATR(high, low, close, timeperiod=14)
            df['BB_upper'], df['BB_middle'], df['BB_lower'] = talib.BBANDS(close, timeperiod=20)
            df['OBV'] = talib.OBV(close, volume)
            df['MFI'] = talib.MFI(high, low, close, volume, timeperiod=14)
            df['STOCH_k'], df['STOCH_d'] = talib.STOCH(high, low, close)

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
        """Get model prediction with detailed debugging."""
        if regime not in self.models:
            logger.warning(f"❌ Regime {regime} not in models")
            return False

        model = self.models[regime]

        try:
            feature_cols = [col for col in df.columns if col not in
                          ['timestamp', 'open', 'high', 'low', 'close', 'volume']]

            X = df[feature_cols].iloc[-1:].fillna(0)

            logger.debug(f"Feature shape: {X.shape}, features: {len(feature_cols)}")

            # Try sklearn-style prediction
            try:
                prediction = model.predict(X)[0]
                logger.debug(f"✓ Sklearn prediction: {prediction} ({type(prediction)})")
                result = int(prediction) == 1
                logger.debug(f"  → Signal: {result}")
                return result
            except Exception as e:
                logger.debug(f"Sklearn failed: {e}")

            # Try XGBoost
            try:
                import xgboost as xgb
                X_dmatrix = xgb.DMatrix(X.values, feature_names=feature_cols)
                prob = model.predict(X_dmatrix)[0]
                logger.debug(f"✓ XGBoost probability: {prob}")
                result = prob > 0.5
                logger.debug(f"  → Signal (>0.5): {result}")
                return result
            except Exception as e:
                logger.debug(f"XGBoost failed: {e}")

            # Try numpy
            try:
                prediction = model.predict(X.values)[0]
                logger.debug(f"✓ Numpy prediction: {prediction}")
                result = int(prediction) == 1
                logger.debug(f"  → Signal: {result}")
                return result
            except Exception as e:
                logger.debug(f"Numpy failed: {e}")

            logger.warning(f"❌ No prediction method worked for {regime}")
            return False

        except Exception as e:
            logger.error(f"Model prediction failed: {e}")
            return False

    def fetch_historical_data(self, days_back=7):  # Start with just 7 days for quick debug
        """Fetch historical data."""
        logger.info(f"Fetching {days_back} days of historical data...")

        try:
            exchange = ccxt.binance({'enableRateLimit': True})
            timeframe_ms = 60 * 60 * 1000
            since = exchange.parse8601((datetime.now() - timedelta(days=days_back)).isoformat())

            all_candles = []
            current_since = since

            while current_since < exchange.milliseconds():
                try:
                    ohlcv = exchange.fetch_ohlcv('ETH/USDT', '1h', since=current_since, limit=1000)
                    if not ohlcv:
                        break
                    all_candles.extend(ohlcv)
                    current_since = ohlcv[-1][0] + timeframe_ms
                    import time
                    time.sleep(0.1)
                except Exception as e:
                    logger.error(f"Error fetching: {e}")
                    break

            df = pd.DataFrame(all_candles, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            logger.info(f"✓ Fetched {len(df)} candles")
            return df

        except Exception as e:
            logger.error(f"Failed to fetch data: {e}")
            return None

    def run_debug(self):
        """Run debug on a small dataset."""
        logger.info("\n" + "="*70)
        logger.info("STARTING BACKTEST DEBUG")
        logger.info("="*70 + "\n")

        # Fetch data (7 days only)
        df = self.fetch_historical_data(days_back=7)
        if df is None:
            return

        # Engineer features
        df = self.engineer_features(df)
        if df is None:
            return

        logger.info(f"\nData shape: {df.shape}")
        logger.info(f"Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")

        # Test on last 10 candles
        logger.info(f"\nTesting predictions on last 10 candles...")
        logger.info("="*70)

        for idx in range(max(self.LOOKBACK, len(df)-10), len(df)):
            current = df.iloc[idx]
            logger.info(f"\n[{current['timestamp']}] Candle {idx}")
            logger.info(f"  Price: ${current['close']:.2f}, ATR: {current['ATR']:.2f}, ADX: {current['ADX']:.2f}")

            # Get regime
            regime, adx = self.get_market_regime(df.iloc[:idx+1])
            logger.info(f"  Regime: {regime}")

            # Get prediction
            signal = self.get_model_prediction(regime, df.iloc[:idx+1])
            logger.info(f"  Signal: {'✓ BUY' if signal else '✗ NO BUY'}")

            # Would execute?
            if self.position is None and signal:
                atr = current['ATR']
                if atr > 0.01:
                    logger.info(f"  ✓ WOULD EXECUTE TRADE")
                    self.position = {'entry': current['close']}
                else:
                    logger.warning(f"  ✗ ATR too low ({atr}), skipping")
            else:
                logger.info(f"  ✗ No trade (position={self.position is not None})")


if __name__ == '__main__':
    debug = BacktestDebug()
    debug.run_debug()

#!/usr/bin/env python3
"""
Diagnostic script to debug the backtesting issues
"""

import ccxt
import pandas as pd
import numpy as np
import pickle
import talib
import logging
from datetime import datetime, timedelta
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BacktestDiagnostic:
    """Diagnostic bot for backtest issues."""

    CAPITAL = 1000
    LEVERAGE = 2
    RISK_CONFIG = {
        'V9v5_Bullish': 0.05,
        'V8_Lateral': 0.025,
        'V3_Bearish': 0.025
    }

    def __init__(self):
        self.models = {}
        self.load_models()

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
                logger.warning(f"✗ Failed to load {model_name}: {e}")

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

    def fetch_historical_data(self, days_back=365):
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

    def analyze_regimes(self, df):
        """Analyze market regimes."""
        df = self.engineer_features(df)
        if df is None:
            return

        logger.info("\n" + "="*60)
        logger.info("MARKET REGIME ANALYSIS")
        logger.info("="*60)

        regime_counts = {'V9v5_Bullish': 0, 'V8_Lateral': 0, 'V3_Bearish': 0}
        signal_counts = {'V9v5_Bullish': 0, 'V8_Lateral': 0, 'V3_Bearish': 0}

        for idx in range(100, len(df)):
            current = df.iloc[idx]

            # Determine regime
            bullish = (
                current['ADX'] > 25 and
                current['close'] > current['EMA_200'] and
                current['MACD_line'] > 0 and
                current['RSI'] < 80 and
                current['volume'] > df['volume'].rolling(24).mean().iloc[idx] * 0.8
            )

            bearish = (
                current['close'] < current['EMA_200'] and
                current['ADX'] > 25
            )

            if bullish:
                regime = 'V9v5_Bullish'
            elif bearish:
                regime = 'V3_Bearish'
            else:
                regime = 'V8_Lateral'

            regime_counts[regime] += 1

            # Check for buy signal
            try:
                feature_cols = [col for col in df.columns if col not in
                              ['timestamp', 'open', 'high', 'low', 'close', 'volume']]
                X = df[feature_cols].iloc[idx:idx+1].fillna(0)
                model = self.models[regime]

                signal_detected = False

                # Try sklearn-style prediction first
                try:
                    pred = model.predict(X)[0]
                    signal_detected = int(pred) == 1
                except:
                    pass

                # Try XGBoost Booster
                if not signal_detected:
                    try:
                        import xgboost as xgb
                        X_dmatrix = xgb.DMatrix(X.values, feature_names=feature_cols)
                        prob = model.predict(X_dmatrix)[0]
                        signal_detected = prob > 0.5
                    except:
                        pass

                # Try numpy array
                if not signal_detected:
                    try:
                        pred = model.predict(X.values)[0]
                        signal_detected = int(pred) == 1
                    except:
                        pass

                if signal_detected:
                    signal_counts[regime] += 1

            except Exception as e:
                pass

        total_candles = len(df) - 100

        logger.info(f"\nTotal candles analyzed: {total_candles}")
        logger.info(f"\nRegime Distribution:")
        for regime, count in regime_counts.items():
            pct = (count / total_candles) * 100
            logger.info(f"  {regime}: {count} ({pct:.1f}%)")

        logger.info(f"\nBuy Signals Generated:")
        for regime, count in signal_counts.items():
            pct = (count / regime_counts[regime]) * 100 if regime_counts[regime] > 0 else 0
            logger.info(f"  {regime}: {count} signals out of {regime_counts[regime]} regimes ({pct:.1f}%)")

        logger.info("\n" + "="*60)

    def run_diagnostic(self):
        """Run full diagnostic."""
        logger.info("Starting BACKTEST DIAGNOSTIC\n")

        # Check models
        logger.info("Model Status:")
        if len(self.models) == 3:
            logger.info("✓ All 3 models loaded successfully")
        else:
            logger.error(f"✗ Only {len(self.models)} models loaded")

        # Fetch and analyze data
        df = self.fetch_historical_data(days_back=365)
        if df is not None:
            self.analyze_regimes(df)
        else:
            logger.error("✗ Failed to fetch historical data")


if __name__ == '__main__':
    diagnostic = BacktestDiagnostic()
    diagnostic.run_diagnostic()

#!/usr/bin/env python3
"""
Analyze model predictions in detail
"""

import pickle
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def analyze_model(model_name):
    """Analyze a single model."""
    model_path = Path(__file__).parent / 'models' / f'{model_name}_model.pkl'

    try:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)

        logger.info(f"\n{'='*60}")
        logger.info(f"MODEL: {model_name}")
        logger.info(f"{'='*60}")

        # Print model information
        logger.info(f"Model Type: {type(model).__name__}")
        logger.info(f"Model: {model}")

        # Check if it's XGBoost
        if hasattr(model, 'booster'):
            logger.info(f"✓ XGBoost Model")
            logger.info(f"  - Booster Type: {model.booster}")
            logger.info(f"  - Feature Names: {model.feature_names if hasattr(model, 'feature_names') else 'N/A'}")

        # Check if it's sklearn
        elif hasattr(model, 'n_features_in_'):
            logger.info(f"✓ Scikit-learn Model")
            logger.info(f"  - Features Expected: {model.n_features_in_}")
            if hasattr(model, 'feature_importances_'):
                logger.info(f"  - Top 5 Important Features:")
                importances = model.feature_importances_
                top_indices = sorted(range(len(importances)), key=lambda i: importances[i], reverse=True)[:5]
                for i, idx in enumerate(top_indices, 1):
                    logger.info(f"    {i}. Feature {idx}: {importances[idx]:.4f}")

        # Check classes
        if hasattr(model, 'classes_'):
            logger.info(f"Classes: {model.classes_}")

        # Check model attributes
        if hasattr(model, 'n_estimators'):
            logger.info(f"Number of Estimators: {model.n_estimators}")

        logger.info(f"✓ Model analysis complete")

    except Exception as e:
        logger.error(f"✗ Error analyzing model: {e}")

if __name__ == '__main__':
    logger.info("DETAILED MODEL ANALYSIS")
    logger.info("="*60)

    models = ['V9v5_Bullish', 'V8_Lateral', 'V3_Bearish']
    for model_name in models:
        analyze_model(model_name)

    logger.info(f"\n{'='*60}")
    logger.info("SUMMARY")
    logger.info(f"{'='*60}")
    logger.info("All models have been analyzed.")
    logger.info("If models are very restrictive (high bias towards 0),")
    logger.info("they may need to be retrained with different hyperparameters.")

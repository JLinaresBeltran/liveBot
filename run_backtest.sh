#!/bin/bash

# LIVEBOT Backtest Execution Script
# Activates virtual environment and runs backtest with detailed output

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "================================================"
echo "LIVEBOT - Backtest Execution"
echo "================================================"
echo "Working Directory: $SCRIPT_DIR"
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "❌ Error: Virtual environment not found"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

echo "Python version: $(python3 --version)"
echo ""

# Run backtest
echo "================================================"
echo "Starting Backtest (1 year of ETH/USDT 1h data)"
echo "================================================"
echo ""

python3 backtest.py

echo ""
echo "================================================"
echo "Backtest Complete!"
echo "================================================"
echo ""
echo "Results saved to:"
echo "  - results/backtest_results.json"
echo "  - logs/trading_bot_*.log"
echo ""

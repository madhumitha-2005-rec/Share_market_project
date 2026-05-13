#!/bin/bash

echo "🚀 Starting AI Stock Market Analysis Platform..."
echo ""
echo "Features:"
echo "  ✓ Real-time stock data streaming"
echo "  ✓ AI-powered sentiment analysis"
echo "  ✓ Technical indicators (RSI, MACD, Bollinger Bands)"
echo "  ✓ Risk metrics (Volatility, Sharpe Ratio, VaR)"
echo "  ✓ Interactive charts"
echo "  ✓ Financial news integration"
echo ""
echo "Server starting at: http://localhost:8000"
echo "Press Ctrl+C to stop"
echo ""

source venv/bin/activate
python app.py

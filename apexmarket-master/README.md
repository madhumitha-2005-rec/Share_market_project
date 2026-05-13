# Stock Market Intelligence Platform

Professional real-time stock market analysis platform with AI predictions, sentiment analysis, and technical indicators.

![Platform](https://img.shields.io/badge/Status-Production%20Ready-green)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)

## Features

### Core Capabilities
-  **Real-time Stock Quotes** - Live prices via Finnhub API
-  **Historical Data Analysis** - 90 days of OHLCV data via Alpha Vantage
-  **ML Price Predictions** - BUY/SELL/HOLD signals with confidence scores
-  **AI Sentiment Analysis** - VADER NLP + Gemini AI integration
-  **Technical Indicators** - RSI, MACD, Bollinger Bands, Moving Averages
-  **Risk Metrics** - Volatility, Sharpe Ratio, VaR, Max Drawdown
-  **Financial News** - Real-time news integration
-  **WebSocket Updates** - Live price streaming every 5 seconds
-  **Interactive Charts** - Plotly candlestick and indicator charts

### Technical Stack
- **Backend**: FastAPI (async Python)
- **Data Sources**: Alpha Vantage, Finnhub, YFinance
- **ML**: Scikit-learn (Gradient Boosting)
- **Sentiment**: VADER NLP, Gemini AI
- **Charts**: Plotly.js
- **Real-time**: WebSockets
- **UI**: Professional dark theme (Bloomberg-inspired)

## Quick Start

### Option 1: Docker (Recommended)

```bash
docker compose up -d

docker compose logs -f

docker compose down
```

Access at: **http://localhost:8000**

### Option 2: Manual Setup

```bash
pip install -r requirements.txt

python app.py
```

## Configuration

### API Keys Setup

Create a `.env` file in the project root:

```env
FINNHUB_API_KEY=your_finnhub_key
ALPHA_VANTAGE_API_KEY=your_alphavantage_key
GEMINI_API_KEY=your_gemini_key  # Optional
```

## API Endpoints

### Stock Analysis
```bash
GET /api/analyze/{ticker}
```
Returns comprehensive analysis including:
- Current price and company info
- ML prediction (BUY/SELL/HOLD)
- Price targets and stop-loss
- Technical signals (RSI, MACD, BB)
- Risk metrics
- Sentiment analysis from news
- Interactive charts

**Example:**
```bash
curl http://localhost:8000/api/analyze/AAPL
```

### Trending Stocks
```bash
GET /api/trending
```
Returns real-time prices for popular stocks (AAPL, MSFT, GOOGL, TSLA, NVDA, META, AMZN)

### Sentiment Analysis
```bash
POST /api/sentiment/analyze
Content-Type: application/json

{
  "text": "Apple reports record earnings with strong iPhone sales",
  "ticker": "AAPL"
}
```

Returns structured sentiment:
```json
{
  "sentiment_classification": "Strongly Bullish",
  "sentiment_score": 0.78,
  "confidence": 0.85,
  "key_drivers": ["earnings beat", "revenue growth"],
  "market_theme": "Earnings Season",
  "reasoning": "..."
}
```

### Health Check
```bash
GET /api/health
```
Returns system status and data source availability

### WebSocket (Real-time Updates)
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/realtime/AAPL');
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log(data.data.price); // Real-time price
};
```

## Features Deep Dive

### 1. ML Price Prediction
- **Algorithm**: Gradient Boosting Classifier
- **Features**: RSI, MACD, Bollinger Bands, price momentum, volume changes
- **Output**: BUY/SELL/HOLD with confidence percentage
- **Includes**: Price targets, stop-loss levels, upside/downside probabilities

### 2. Sentiment Analysis
- **Primary**: VADER sentiment analyzer
- **Enhanced**: Gemini AI (optional)
- **Detects**: Margin compression, revenue changes, earnings beats/misses, layoffs, guidance changes
- **Output**: Classification (Strongly Bullish to Strongly Bearish), score (-1 to +1), key drivers

### 3. Technical Indicators
- **RSI**: Relative Strength Index (14-period)
- **MACD**: Moving Average Convergence Divergence
- **Bollinger Bands**: 20-period with 2 std dev
- **Moving Averages**: SMA 20, EMA 12
- **Signals**: Automated BUY/SELL signals based on indicator crossovers

### 4. Risk Assessment
- **Volatility**: Annualized standard deviation
- **VaR**: Value at Risk (95% confidence)
- **Sharpe Ratio**: Risk-adjusted returns
- **Max Drawdown**: Largest peak-to-trough decline
- **Risk Level**: Low/Medium/High classification

## Docker Deployment

### Development
```bash
docker compose up
```

### Production
```bash
docker build -t stock-platform .

# Run with environment variables
docker run -d \
  -p 8000:8000 \
  -e FINNHUB_API_KEY=your_key \
  -e ALPHA_VANTAGE_API_KEY=your_key \
  --name stock-platform \
  --restart unless-stopped \
  stock-platform
```

## Usage Examples

### Analyze a Stock
1. Enter ticker symbol (e.g., AAPL, TSLA, MSFT)
2. Click "Analyze"
3. View:
   - Real-time price with live updates
   - AI prediction (BUY/SELL/HOLD)
   - Price targets and probabilities
   - Sentiment from news
   - Technical signals
   - Risk metrics
   - Interactive charts

### Custom Sentiment Analysis
1. Click "Sentiment Tool" button
2. Paste financial text (news, earnings report, etc.)
3. Get instant sentiment classification with key drivers

### Monitor Trending Stocks
- View real-time prices for popular stocks
- Click any ticker to analyze instantly

### Architecture
- **Async**: FastAPI for high performance
- **Multi-source**: Fallback system for data reliability
- **Real-time**: WebSocket for live updates
- **Modular**: Clean separation of concerns

## Performance

- **Real-time quote**: ~200ms (Finnhub)
- **Historical data**: ~500ms (Alpha Vantage)
- **Full analysis**: 2-5 seconds
- **WebSocket update**: Every 5 seconds
- **Concurrent users**: Supports 100+ simultaneous connections

## Rate Limits

| Service | Free Tier | Usage |
|---------|-----------|-------|
| Finnhub | 60 calls/min | Real-time quotes, news |
| Alpha Vantage | 500 calls/day | Historical data |
| Gemini AI | Varies | Sentiment analysis |

## Troubleshooting

### Issue: Prices showing $0
**Solution**: Check API keys in `.env` file, verify internet connection

### Issue: Historical data unavailable
**Solution**: Wait for rate limit reset (Alpha Vantage: 500/day), or use different ticker

### Issue: Modal won't close
**Solution**: Fixed in latest version - click X or outside modal

### Issue: Charts not loading
**Solution**: Ensure Plotly CDN is accessible, check browser console

### Issue: WebSocket disconnects
**Solution**: Normal behavior - reconnects automatically every 5 seconds

## Development

### Run in Development Mode
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

### Add New Features
1. Backend logic: `backend/utils/`
2. API endpoint: `app.py`
3. Frontend: `frontend/static/app.js`
4. Styling: `frontend/static/style.css`

## Contributing

This is a personal project, but feel free to fork and customize for your needs.

## License

MIT License - Free to use and modify

## Support

For issues or questions:
1. Check this README
2. Review the code comments
3. Test with known working tickers (AAPL, MSFT)
4. Verify API keys are valid

## Roadmap

Future enhancements:
- [ ] LSTM/Transformer models for predictions
- [ ] Multi-timeframe analysis (1D, 1W, 1M)
- [ ] Portfolio optimization
- [ ] Backtesting framework
- [ ] Alert system for signals
- [ ] Social media sentiment integration
- [ ] Options analysis
- [ ] Crypto support

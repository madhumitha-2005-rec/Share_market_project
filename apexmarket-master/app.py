from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import asyncio
import json
from datetime import datetime
from dotenv import load_dotenv
import uvicorn
import os

load_dotenv(".env")

from backend.utils.data_loader import get_stock_data, get_stock_info, get_realtime_price, get_batch_realtime_prices
from backend.utils.technicals import add_technical_indicators, get_trading_signals
from backend.utils.sentiment import analyze_financial_sentiment, aggregate_sentiment
from backend.utils.news_api import get_stock_news
from backend.utils.risk import calculate_risk_metrics
from backend.utils.charts import create_candlestick_chart, create_indicator_chart
from backend.utils.predictor import predict_next_move, get_price_target

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "frontend", "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "frontend", "templates")

BASE_PATH = os.getenv("BASE_PATH", "")

app = FastAPI(
    title="AI Stock Market Analysis Platform",
    root_path=BASE_PATH
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=TEMPLATES_DIR)

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/analyze/{ticker}")
async def analyze_stock(ticker: str):
    """Comprehensive stock analysis endpoint"""
    ticker = ticker.upper()
    
    try:
        df = get_stock_data(ticker, period="3mo")
        if df is None or df.empty:
            return JSONResponse({
                "error": "Data temporarily unavailable",
                "message": "Yahoo Finance is rate-limited. Please wait 2-3 minutes and try again, or try a different ticker.",
                "ticker": ticker,
                "suggestion": "The trending stocks panel uses real-time data from Finnhub which is working fine."
            }, status_code=503)
        
        df = add_technical_indicators(df)
        
        info = get_stock_info(ticker)
        
        price_data = get_realtime_price(ticker)
        
        signals = get_trading_signals(df)
        
        risk = calculate_risk_metrics(df)
        
        prediction = predict_next_move(df)
        price_target = get_price_target(df, prediction)
        
        try:
            news = get_stock_news(ticker)
            headlines = [n['headline'] for n in news]
            sentiment = aggregate_sentiment(headlines, ticker)
        except:
            news = []
            sentiment = {"overall_score": 0, "classification": "Neutral", "article_count": 0}
        
        price_chart = create_candlestick_chart(df)
        indicator_chart = create_indicator_chart(df)
        
        return {
            "ticker": ticker,
            "company_info": info,
            "current_price": price_data,
            "prediction": prediction,
            "price_target": price_target,
            "technical_signals": signals,
            "risk_metrics": risk,
            "sentiment_analysis": sentiment,
            "news": news[:5],
            "charts": {
                "price": price_chart,
                "indicators": indicator_chart
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        print(f"Error analyzing {ticker}: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse({
            "error": "Analysis failed",
            "message": str(e),
            "ticker": ticker
        }, status_code=500)

@app.post("/api/sentiment/analyze")
async def analyze_text_sentiment(request: Request):
    """Analyze custom financial text for sentiment"""
    data = await request.json()
    text = data.get("text", "")
    ticker = data.get("ticker", None)
    
    result = analyze_financial_sentiment(text, ticker)
    return result

@app.websocket("/ws/realtime/{ticker}")
async def websocket_endpoint(websocket: WebSocket, ticker: str):
    """WebSocket for real-time price updates"""
    await manager.connect(websocket)
    try:
        while True:
            price_data = get_realtime_price(ticker.upper())
            await websocket.send_json({
                "ticker": ticker.upper(),
                "data": price_data,
                "timestamp": datetime.now().isoformat()
            })
            await asyncio.sleep(5)  # Update every 5 seconds
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/api/trending")
async def get_trending_stocks():
    """Get trending stocks with real-time prices"""
    tickers = ["AAPL", "MSFT", "GOOGL", "TSLA", "NVDA", "META", "AMZN"]
    
    prices = get_batch_realtime_prices(tickers)
    
    trending = []
    for ticker in tickers:
        price_data = prices.get(ticker, {"price": 0, "change_percent": 0})
        trending.append({
            "ticker": ticker,
            "price": price_data['price'],
            "change_percent": price_data['change_percent']
        })
    
    return {"trending": trending}
    
@app.get("/api/debug/envs")
async def get_envs():
    """Expose environment variables for debugging (masked)"""
    envs = {}
    for k, v in os.environ.items():
        if any(secret in k.upper() for secret in ["FINNHUB", "ALPHA_VANTAGE","GEMINI"]):
            if len(v) > 8:
                envs[k] = f"{v[:4]}...{v[-4:]}"
            else:
                envs[k] = "********"
        else:
            envs[k] = v
    return envs

@app.get("/api/health")
async def health_check():
    """Check API health and data sources"""
    import os
    
    finnhub_status = "Active" if os.getenv("FINNHUB_API_KEY") else "Not configured"
    alpha_vantage_status = "Active" if os.getenv("ALPHA_VANTAGE_API_KEY") else "Not configured"
    
    test_price = get_realtime_price("AAPL")
    realtime_working = test_price['price'] > 0
    
    test_historical = get_stock_data("AAPL", period="1mo")
    historical_working = test_historical is not None and not test_historical.empty
    
    return {
        "status": "healthy" if (realtime_working and historical_working) else "degraded",
        "data_sources": {
            "alpha_vantage": alpha_vantage_status,
            "finnhub": finnhub_status,
            "yfinance": "Fallback available"
        },
        "capabilities": {
            "real_time_quotes": "Working" if realtime_working else "Issues",
            "historical_data": "Working" if historical_working else "Issues",
            "full_analysis": "Available" if (realtime_working and historical_working) else "Limited"
        },
        "test_results": {
            "ticker": "AAPL",
            "real_time_price": test_price['price'],
            "historical_rows": len(test_historical) if historical_working else 0
        }
    }

if __name__ == "__main__":
    
    finnhub_key = os.getenv("FINNHUB_API_KEY", "")
    alpha_key = os.getenv("ALPHA_VANTAGE_API_KEY", "")

    print("\n" + "="*60)
    print("AI Stock Market Analysis Platform")
    print("="*60)
    print(f"Alpha Vantage: {'Configured' if alpha_key else 'Not configured'}")
    print(f"Finnhub API:   {'Configured' if finnhub_key else 'Not configured'}")
    print(f"Server:        http://0.0.0.0:8000")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)

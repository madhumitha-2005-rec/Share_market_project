import yfinance as yf
import pandas as pd
import requests
import os
from datetime import datetime, timedelta
import time
from dotenv import load_dotenv

load_dotenv()

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY", "")

def get_stock_data_alpha_vantage(ticker):
    """Fetch historical data from Alpha Vantage"""
    if not ALPHA_VANTAGE_API_KEY:
        return None
    
    try:
        url = f"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol={ticker}&outputsize=compact&apikey={ALPHA_VANTAGE_API_KEY}"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if "Time Series (Daily)" in data:
            time_series = data["Time Series (Daily)"]
            
            dates = []
            opens = []
            highs = []
            lows = []
            closes = []
            volumes = []
            
            for date, values in sorted(time_series.items()):
                dates.append(pd.to_datetime(date))
                opens.append(float(values["1. open"]))
                highs.append(float(values["2. high"]))
                lows.append(float(values["3. low"]))
                closes.append(float(values["4. close"]))
                volumes.append(int(values["5. volume"]))
            
            df = pd.DataFrame({
                'Date': dates,
                'Open': opens,
                'High': highs,
                'Low': lows,
                'Close': closes,
                'Volume': volumes
            })
            
            return df
    except Exception as e:
        print(f"Alpha Vantage error for {ticker}: {e}")
    
    return None

def get_realtime_price_finnhub(ticker):
    """Get real-time price from Finnhub"""
    if not FINNHUB_API_KEY:
        return None
    
    try:
        url = f"https://finnhub.io/api/v1/quote?symbol={ticker}&token={FINNHUB_API_KEY}"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        if 'c' in data and data['c'] > 0:
            current = data['c']
            prev_close = data['pc']
            change = current - prev_close
            change_pct = (change / prev_close) * 100
            
            return {
                "price": round(current, 2),
                "change": round(change, 2),
                "change_percent": round(change_pct, 2),
                "high": round(data.get('h', current), 2),
                "low": round(data.get('l', current), 2),
                "open": round(data.get('o', current), 2)
            }
    except Exception as e:
        print(f"Finnhub error for {ticker}: {e}")
    
    return None

def get_realtime_price_yfinance(ticker):
    """Fallback to yfinance with retry"""
    try:
        stock = yf.Ticker(ticker)
        
        # Try fast_info first
        try:
            info = stock.fast_info
            current = info.last_price
            prev_close = info.previous_close
            
            if current and prev_close:
                change = current - prev_close
                change_pct = (change / prev_close) * 100
                
                return {
                    "price": round(current, 2),
                    "change": round(change, 2),
                    "change_percent": round(change_pct, 2),
                    "high": round(info.day_high or current, 2),
                    "low": round(info.day_low or current, 2),
                    "open": round(info.open or current, 2)
                }
        except:
            pass
        
        # Fallback to history
        hist = stock.history(period="2d", interval="1d")
        if len(hist) >= 2:
            current = hist['Close'].iloc[-1]
            prev_close = hist['Close'].iloc[-2]
            change = current - prev_close
            change_pct = (change / prev_close) * 100
            
            return {
                "price": round(current, 2),
                "change": round(change, 2),
                "change_percent": round(change_pct, 2),
                "high": round(hist['High'].iloc[-1], 2),
                "low": round(hist['Low'].iloc[-1], 2),
                "open": round(hist['Open'].iloc[-1], 2)
            }
    except Exception as e:
        print(f"YFinance error for {ticker}: {e}")
    
    return None

def get_stock_data_finnhub(ticker, days=90):
    """Fetch historical data from Finnhub"""
    if not FINNHUB_API_KEY:
        return None
    
    try:
        to_date = int(datetime.now().timestamp())
        from_date = int((datetime.now() - timedelta(days=days)).timestamp())
        
        url = f"https://finnhub.io/api/v1/stock/candle?symbol={ticker}&resolution=D&from={from_date}&to={to_date}&token={FINNHUB_API_KEY}"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get('s') == 'ok' and 'c' in data:
            df = pd.DataFrame({
                'Date': pd.to_datetime(data['t'], unit='s'),
                'Open': data['o'],
                'High': data['h'],
                'Low': data['l'],
                'Close': data['c'],
                'Volume': data['v']
            })
            return df
    except Exception as e:
        print(f"Finnhub historical error for {ticker}: {e}")
    
    return None

def get_stock_data(ticker, period="1mo", interval="1d"):
    """Fetch historical stock data with multiple sources"""
    # Try Alpha Vantage first (most reliable)
    df = get_stock_data_alpha_vantage(ticker)
    if df is not None and not df.empty:
        # Filter by period if needed
        if period == "1mo":
            df = df.tail(30)
        elif period == "3mo":
            df = df.tail(90)
        return df
    
    # Try Finnhub
    period_days = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365}
    days = period_days.get(period, 90)
    df = get_stock_data_finnhub(ticker, days)
    if df is not None and not df.empty:
        return df
    
    # Last resort: yfinance
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period=period, interval=interval)
        if not df.empty:
            df.reset_index(inplace=True)
            return df
    except Exception as e:
        print(f"YFinance failed for {ticker}: {e}")
    
    return None

def get_stock_info(ticker):
    """Get company information with retry"""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        # Check if we got valid data
        if info and 'symbol' in info:
            return {
                "name": info.get("longName", info.get("shortName", ticker)),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", 0),
                "dividend_yield": info.get("dividendYield", 0),
                "52w_high": info.get("fiftyTwoWeekHigh", 0),
                "52w_low": info.get("fiftyTwoWeekLow", 0),
            }
    except:
        pass
    
    # Fallback to basic info
    return {
        "name": ticker,
        "sector": "Technology",
        "industry": "N/A",
        "market_cap": 0,
        "pe_ratio": 0,
        "dividend_yield": 0,
        "52w_high": 0,
        "52w_low": 0
    }

def get_realtime_price(ticker):
    """Get current real-time price with multiple fallbacks"""
    # Try Finnhub first (most reliable for real-time)
    result = get_realtime_price_finnhub(ticker)
    if result:
        return result
    
    # Fallback to yfinance
    result = get_realtime_price_yfinance(ticker)
    if result:
        return result
    
    # Last resort: return zeros
    return {
        "price": 0,
        "change": 0,
        "change_percent": 0,
        "high": 0,
        "low": 0,
        "open": 0
    }

def get_batch_realtime_prices(tickers):
    """Get real-time prices for multiple tickers efficiently"""
    results = {}
    
    # Try Finnhub batch request
    if FINNHUB_API_KEY:
        for ticker in tickers:
            price_data = get_realtime_price_finnhub(ticker)
            if price_data:
                results[ticker] = price_data
            time.sleep(0.1)  # Rate limiting
    
    # Fill missing with yfinance
    for ticker in tickers:
        if ticker not in results:
            price_data = get_realtime_price_yfinance(ticker)
            if price_data:
                results[ticker] = price_data
            else:
                results[ticker] = {"price": 0, "change": 0, "change_percent": 0}
    
    return results

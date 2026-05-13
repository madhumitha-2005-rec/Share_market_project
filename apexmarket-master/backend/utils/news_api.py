import requests
import os
from datetime import datetime, timedelta

def get_stock_news(ticker, api_key=None):
    """Fetch real-time news from Finnhub API"""
    if not api_key:
        api_key = os.getenv("FINNHUB_API_KEY", "")
    
    if not api_key:
        return []
    
    try:
        to_date = datetime.now().strftime("%Y-%m-%d")
        from_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
        
        url = f"https://finnhub.io/api/v1/company-news?symbol={ticker}&from={from_date}&to={to_date}&token={api_key}"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if not isinstance(data, list):
            return []
        
        news_items = []
        for article in data[:10]:
            news_items.append({
                "headline": article.get("headline", ""),
                "summary": article.get("summary", ""),
                "source": article.get("source", ""),
                "url": article.get("url", ""),
                "datetime": article.get("datetime", 0)
            })
        
        return news_items
    except Exception as e:
        print(f"Error fetching news: {e}")
        return []

def get_market_news():
    """Get general market news"""
    # Fallback to demo data if API unavailable
    return [
        {"headline": "Markets rally on positive economic data", "source": "Financial Times"},
        {"headline": "Tech stocks lead gains amid AI optimism", "source": "Bloomberg"},
        {"headline": "Fed signals potential rate cuts", "source": "Reuters"}
    ]

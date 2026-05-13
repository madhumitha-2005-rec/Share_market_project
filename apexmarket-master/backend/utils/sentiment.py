import google.generativeai as genai
import os
import json
from dotenv import load_dotenv
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-1.5-flash')
else:
    model = None

def analyze_with_gemini(text, ticker=None):
    """Advanced sentiment analysis using Gemini AI"""
    if not model or not text:
        return fallback_sentiment(text, ticker)
    
    prompt = f"""You are a financial sentiment analyst. Analyze this text and respond ONLY with valid JSON:

Text: "{text}"
Ticker: {ticker or "Unknown"}

Provide analysis in this exact JSON format:
{{
    "companies_detected": [list of company names or tickers],
    "sentiment_classification": "Strongly Bullish" or "Bullish" or "Neutral" or "Bearish" or "Strongly Bearish",
    "sentiment_score": number between -1.0 and 1.0,
    "confidence": number between 0.0 and 1.0,
    "key_drivers": [list of 2-4 key factors like "earnings decline", "margin compression", "revenue miss"],
    "market_theme": "brief theme description",
    "reasoning": "2-3 sentence explanation"
}}

Rules:
- Negative financial metrics = bearish sentiment
- Declining margins, revenue, profits = bearish
- Missing expectations = bearish
- Growth, beats, positive guidance = bullish
- Be precise with sentiment_score based on severity"""

    try:
        response = model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Extract JSON from response
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()
        
        result = json.loads(result_text)
        
        # Ensure ticker is included
        if ticker and ticker not in result.get("companies_detected", []):
            result["companies_detected"].insert(0, ticker)
        
        return result
    except Exception as e:
        print(f"Gemini API unavailable, using enhanced fallback analysis")
        return fallback_sentiment(text, ticker)

def fallback_sentiment(text, ticker):
    """Fallback sentiment analysis"""
    analyzer = SentimentIntensityAnalyzer()
    
    if not text:
        return {
            "companies_detected": [ticker] if ticker else [],
            "sentiment_classification": "Neutral",
            "sentiment_score": 0.0,
            "confidence": 0.0,
            "key_drivers": [],
            "market_theme": "",
            "reasoning": "No text provided"
        }
    
    # Enhanced keyword detection
    text_lower = text.lower()
    
    # Negative indicators
    negative_keywords = {
        "margin compression": ["margin came down", "margin declined", "margin fell", "margin dropped"],
        "revenue decline": ["revenue down", "revenue fell", "sales declined", "revenue miss"],
        "earnings miss": ["earnings miss", "eps miss", "profit down", "loss"],
        "guidance cut": ["lowered guidance", "reduced outlook", "cut forecast"],
        "layoffs": ["layoffs", "job cuts", "workforce reduction"],
        "regulatory risk": ["lawsuit", "investigation", "fine", "penalty"]
    }
    
    # Positive indicators
    positive_keywords = {
        "strong earnings": ["earnings beat", "profit surge", "eps beat", "record profit"],
        "revenue growth": ["revenue growth", "sales growth", "revenue beat"],
        "margin expansion": ["margin expansion", "margin improved", "margin increased"],
        "positive guidance": ["raised guidance", "increased outlook", "upgraded forecast"]
    }
    
    drivers = []
    sentiment_adjustment = 0
    
    # Check negative indicators
    for driver, keywords in negative_keywords.items():
        if any(kw in text_lower for kw in keywords):
            drivers.append(driver)
            sentiment_adjustment -= 0.3
    
    # Check positive indicators
    for driver, keywords in positive_keywords.items():
        if any(kw in text_lower for kw in keywords):
            drivers.append(driver)
            sentiment_adjustment += 0.3
    
    # Get base sentiment
    scores = analyzer.polarity_scores(text)
    compound = scores['compound'] + sentiment_adjustment
    compound = max(-1.0, min(1.0, compound))  # Clamp to [-1, 1]
    
    # Classify
    if compound >= 0.5:
        classification = "Strongly Bullish"
    elif compound >= 0.1:
        classification = "Bullish"
    elif compound <= -0.5:
        classification = "Strongly Bearish"
    elif compound <= -0.1:
        classification = "Bearish"
    else:
        classification = "Neutral"
    
    confidence = min(abs(compound) + (len(drivers) * 0.15), 1.0)
    
    return {
        "companies_detected": [ticker] if ticker else [],
        "sentiment_classification": classification,
        "sentiment_score": round(compound, 3),
        "confidence": round(confidence, 3),
        "key_drivers": drivers[:4],
        "market_theme": "Financial Performance" if drivers else "",
        "reasoning": f"Detected {len(drivers)} key indicators. Sentiment score: {compound:.3f}"
    }

def analyze_financial_sentiment(text, ticker=None):
    """Main sentiment analysis function"""
    if GEMINI_API_KEY and model:
        return analyze_with_gemini(text, ticker)
    else:
        return fallback_sentiment(text, ticker)

def aggregate_sentiment(headlines, ticker=None):
    """Aggregate sentiment from multiple headlines"""
    if not headlines:
        return {"overall_score": 0, "classification": "Neutral", "article_count": 0}
    
    total = 0
    sentiments = []
    
    for headline in headlines:
        result = analyze_financial_sentiment(headline, ticker)
        total += result['sentiment_score']
        sentiments.append(result)
    
    avg_score = total / len(headlines)
    
    if avg_score >= 0.3:
        classification = "Bullish"
    elif avg_score <= -0.3:
        classification = "Bearish"
    else:
        classification = "Neutral"
    
    return {
        "overall_score": round(avg_score, 3),
        "classification": classification,
        "article_count": len(headlines),
        "detailed_analysis": sentiments[:5]
    }

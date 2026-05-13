import ta
import pandas as pd

def add_technical_indicators(df):
    """Calculate technical indicators"""
    if df is None or df.empty:
        return None
    
    # RSI
    df['rsi'] = ta.momentum.RSIIndicator(df['Close'], window=14).rsi()
    
    # MACD
    macd = ta.trend.MACD(df['Close'])
    df['macd'] = macd.macd()
    df['macd_signal'] = macd.macd_signal()
    df['macd_diff'] = macd.macd_diff()
    
    # Bollinger Bands
    bb = ta.volatility.BollingerBands(df['Close'])
    df['bb_high'] = bb.bollinger_hband()
    df['bb_low'] = bb.bollinger_lband()
    df['bb_mid'] = bb.bollinger_mavg()
    
    # Moving Averages
    df['sma_20'] = ta.trend.SMAIndicator(df['Close'], window=20).sma_indicator()
    df['ema_12'] = ta.trend.EMAIndicator(df['Close'], window=12).ema_indicator()
    
    # Volume indicators
    df['volume_sma'] = df['Volume'].rolling(window=20).mean()
    
    return df

def get_trading_signals(df):
    """Generate trading signals from indicators"""
    if df is None or df.empty:
        return {}
    
    latest = df.iloc[-1]
    signals = []
    
    # RSI signals
    if latest['rsi'] < 30:
        signals.append({"type": "BUY", "indicator": "RSI", "reason": "Oversold (RSI < 30)"})
    elif latest['rsi'] > 70:
        signals.append({"type": "SELL", "indicator": "RSI", "reason": "Overbought (RSI > 70)"})
    
    # MACD signals
    if latest['macd_diff'] > 0:
        signals.append({"type": "BUY", "indicator": "MACD", "reason": "Bullish crossover"})
    elif latest['macd_diff'] < 0:
        signals.append({"type": "SELL", "indicator": "MACD", "reason": "Bearish crossover"})
    
    # Bollinger Bands
    if latest['Close'] < latest['bb_low']:
        signals.append({"type": "BUY", "indicator": "BB", "reason": "Price below lower band"})
    elif latest['Close'] > latest['bb_high']:
        signals.append({"type": "SELL", "indicator": "BB", "reason": "Price above upper band"})
    
    return {
        "rsi": round(latest['rsi'], 2),
        "macd": round(latest['macd'], 2),
        "signals": signals
    }

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import os

def prepare_features(df):
    """Prepare features for prediction"""
    if df is None or len(df) < 30:
        return None
    
    features = df[['rsi', 'macd', 'macd_signal', 'bb_high', 'bb_low', 'sma_20', 'ema_12']].copy()
    
    # Add price momentum
    features['price_change'] = df['Close'].pct_change()
    features['volume_change'] = df['Volume'].pct_change()
    
    # Add trend indicators
    features['price_above_sma'] = (df['Close'] > df['sma_20']).astype(int)
    features['macd_positive'] = (df['macd'] > df['macd_signal']).astype(int)
    
    # Fill NaN
    features = features.fillna(0)
    
    return features

def train_prediction_model(df):
    """Train a simple prediction model"""
    features = prepare_features(df)
    if features is None:
        return None, None
    
    # Create target: 1 if price goes up next day, 0 otherwise
    df['target'] = (df['Close'].shift(-1) > df['Close']).astype(int)
    
    # Remove last row (no target)
    features = features[:-1]
    target = df['target'][:-1]
    
    # Train model
    model = GradientBoostingClassifier(n_estimators=100, max_depth=3, random_state=42)
    model.fit(features, target)
    
    # Scaler
    scaler = StandardScaler()
    scaler.fit(features)
    
    return model, scaler

def predict_next_move(df):
    """Predict next price movement"""
    try:
        features = prepare_features(df)
        if features is None:
            return {"prediction": "HOLD", "confidence": 0, "direction": "neutral"}
        
        # Train on historical data
        model, scaler = train_prediction_model(df)
        if model is None:
            return {"prediction": "HOLD", "confidence": 0, "direction": "neutral"}
        
        # Get latest features
        latest = features.iloc[-1:].values
        
        # Predict
        prediction = model.predict(latest)[0]
        probability = model.predict_proba(latest)[0]
        
        confidence = max(probability) * 100
        
        if prediction == 1 and confidence > 55:
            return {
                "prediction": "BUY",
                "confidence": round(confidence, 2),
                "direction": "up",
                "probability_up": round(probability[1] * 100, 2),
                "probability_down": round(probability[0] * 100, 2)
            }
        elif prediction == 0 and confidence > 55:
            return {
                "prediction": "SELL",
                "confidence": round(confidence, 2),
                "direction": "down",
                "probability_up": round(probability[1] * 100, 2),
                "probability_down": round(probability[0] * 100, 2)
            }
        else:
            return {
                "prediction": "HOLD",
                "confidence": round(confidence, 2),
                "direction": "neutral",
                "probability_up": round(probability[1] * 100, 2),
                "probability_down": round(probability[0] * 100, 2)
            }
    except Exception as e:
        print(f"Prediction error: {e}")
        return {"prediction": "HOLD", "confidence": 0, "direction": "neutral"}

def get_price_target(df, prediction):
    """Calculate price target based on prediction"""
    if df is None or df.empty:
        return None
    
    current_price = df['Close'].iloc[-1]
    volatility = df['Close'].pct_change().std()
    
    if prediction['prediction'] == "BUY":
        target = current_price * (1 + volatility * 2)
        stop_loss = current_price * (1 - volatility)
    elif prediction['prediction'] == "SELL":
        target = current_price * (1 - volatility * 2)
        stop_loss = current_price * (1 + volatility)
    else:
        target = current_price
        stop_loss = current_price
    
    return {
        "current_price": round(current_price, 2),
        "target_price": round(target, 2),
        "stop_loss": round(stop_loss, 2),
        "potential_gain": round(((target - current_price) / current_price) * 100, 2)
    }

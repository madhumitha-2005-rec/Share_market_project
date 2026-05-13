import numpy as np
import pandas as pd

def calculate_risk_metrics(df):
    """Calculate comprehensive risk metrics"""
    if df is None or df.empty:
        return {}
    
    returns = df['Close'].pct_change().dropna()
    
    # Volatility (annualized)
    volatility = returns.std() * np.sqrt(252)
    
    # Value at Risk (95% confidence)
    var_95 = np.percentile(returns, 5)
    
    # Sharpe Ratio (assuming 2% risk-free rate)
    risk_free_rate = 0.02
    sharpe = (returns.mean() * 252 - risk_free_rate) / (returns.std() * np.sqrt(252))
    
    # Maximum Drawdown
    cumulative = (1 + returns).cumprod()
    running_max = cumulative.expanding().max()
    drawdown = (cumulative - running_max) / running_max
    max_drawdown = drawdown.min()
    
    # Risk Level Classification
    if volatility < 0.2:
        risk_level = "Low"
    elif volatility < 0.4:
        risk_level = "Medium"
    else:
        risk_level = "High"
    
    return {
        "volatility": round(volatility * 100, 2),
        "var_95": round(var_95 * 100, 2),
        "sharpe_ratio": round(sharpe, 2),
        "max_drawdown": round(max_drawdown * 100, 2),
        "risk_level": risk_level
    }

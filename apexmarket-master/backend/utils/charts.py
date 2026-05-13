import plotly.graph_objects as go
from plotly.subplots import make_subplots

def create_candlestick_chart(df):
    """Generate interactive candlestick chart"""
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.7, 0.3]
    )
    
    fig.add_trace(
        go.Candlestick(
            x=df['Date'],
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='Price',
            increasing_line_color='#10b981',
            decreasing_line_color='#ef4444'
        ),
        row=1, col=1
    )
    
    if 'sma_20' in df.columns:
        fig.add_trace(
            go.Scatter(x=df['Date'], y=df['sma_20'], name='SMA 20', 
                      line=dict(color='#3b82f6', width=1)),
            row=1, col=1
        )
    
    colors = ['#10b981' if df['Close'].iloc[i] >= df['Open'].iloc[i] else '#ef4444' 
              for i in range(len(df))]
    fig.add_trace(
        go.Bar(x=df['Date'], y=df['Volume'], name='Volume', marker_color=colors, opacity=0.5),
        row=2, col=1
    )
    
    fig.update_layout(
        xaxis_rangeslider_visible=False,
        height=600,
        template='plotly_dark',
        paper_bgcolor='#0a0e27',
        plot_bgcolor='#111827',
        font=dict(color='#e4e4e7')
    )
    
    return fig.to_json()

def create_indicator_chart(df):
    """Create technical indicators chart"""
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('RSI', 'MACD')
    )
    
    fig.add_trace(
        go.Scatter(x=df['Date'], y=df['rsi'], name='RSI', line=dict(color='#3b82f6')),
        row=1, col=1
    )
    fig.add_hline(y=70, line_dash="dash", line_color="#ef4444", row=1, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="#10b981", row=1, col=1)
    
    fig.add_trace(
        go.Scatter(x=df['Date'], y=df['macd'], name='MACD', line=dict(color='#3b82f6')),
        row=2, col=1
    )
    fig.add_trace(
        go.Scatter(x=df['Date'], y=df['macd_signal'], name='Signal', line=dict(color='#f59e0b')),
        row=2, col=1
    )
    
    fig.update_layout(
        height=500,
        template='plotly_dark',
        paper_bgcolor='#0a0e27',
        plot_bgcolor='#111827',
        font=dict(color='#e4e4e7')
    )
    
    return fig.to_json()

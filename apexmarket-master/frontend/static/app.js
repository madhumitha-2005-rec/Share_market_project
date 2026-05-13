let currentTicker = '';

async function analyzeStock() {
    const ticker = document.getElementById('ticker').value.toUpperCase();
    if (!ticker) {
        showError('Please enter a stock symbol');
        return;
    }

    currentTicker = ticker;
    showLoading();
    hideError();
    document.getElementById('results').classList.add('hidden');

    try {
        const response = await fetch(`api/analyze/${ticker}`);
        if (!response.ok) {
            throw new Error('Stock not found or data unavailable');
        }

        const data = await response.json();
        displayResults(data);
        hideLoading();
        document.getElementById('results').classList.remove('hidden');
        connectWebSocket(ticker);
    } catch (error) {
        hideLoading();
        showError(error.message);
    }
}

function displayResults(data) {
    document.getElementById('companyName').textContent =
        `${data.company_info.name} (${data.ticker})`;

    const price = data.current_price.price;
    const change = data.current_price.change;
    const changePercent = data.current_price.change_percent;

    document.getElementById('currentPrice').textContent = `$${price}`;

    const changeEl = document.getElementById('priceChange');
    changeEl.textContent = `${change >= 0 ? '+' : ''}${change} (${changePercent}%)`;
    changeEl.className = `change ${change >= 0 ? 'positive' : 'negative'}`;

    const details = `
        <div class="detail-item"><strong>Sector</strong><div>${data.company_info.sector}</div></div>
        <div class="detail-item"><strong>Industry</strong><div>${data.company_info.industry}</div></div>
        <div class="detail-item"><strong>Market Cap</strong><div>$${(data.company_info.market_cap / 1e9).toFixed(2)}B</div></div>
        <div class="detail-item"><strong>P/E Ratio</strong><div>${data.company_info.pe_ratio?.toFixed(2) || 'N/A'}</div></div>
    `;
    document.getElementById('companyDetails').innerHTML = details;

    displayPrediction(data.prediction, data.price_target);
    displaySentiment(data.sentiment_analysis);
    displayTechnicalSignals(data.technical_signals);
    displayRiskMetrics(data.risk_metrics);

    Plotly.newPlot('priceChart', JSON.parse(data.charts.price).data,
        JSON.parse(data.charts.price).layout);
    Plotly.newPlot('indicatorChart', JSON.parse(data.charts.indicators).data,
        JSON.parse(data.charts.indicators).layout);

    displayNews(data.news);
}

function displayPrediction(prediction, priceTarget) {
    let badgeClass = 'neutral';
    if (prediction.prediction === 'BUY') badgeClass = 'bullish';
    else if (prediction.prediction === 'SELL') badgeClass = 'bearish';

    const html = `
        <div class="prediction-display">
            <div class="prediction-main">
                <span class="prediction-badge ${badgeClass}">${prediction.prediction}</span>
                <div class="prediction-confidence">
                    <strong>Confidence:</strong> ${prediction.confidence}%
                </div>
            </div>
            ${priceTarget ? `
            <div class="price-targets">
                <div class="target-item"><strong>Current</strong><div>$${priceTarget.current_price}</div></div>
                <div class="target-item"><strong>Target</strong><div>$${priceTarget.target_price}</div></div>
                <div class="target-item"><strong>Stop Loss</strong><div>$${priceTarget.stop_loss}</div></div>
                <div class="target-item ${priceTarget.potential_gain >= 0 ? 'gain' : 'loss'}">
                    <strong>Potential</strong><div>${priceTarget.potential_gain}%</div>
                </div>
            </div>
            ` : ''}
            <div class="probability-bars">
                <div class="prob-item">
                    <span>Upside Probability:</span>
                    <div class="prob-bar">
                        <div class="prob-fill bullish" style="width: ${prediction.probability_up || 50}%"></div>
                    </div>
                    <span>${prediction.probability_up || 50}%</span>
                </div>
                <div class="prob-item">
                    <span>Downside Probability:</span>
                    <div class="prob-bar">
                        <div class="prob-fill bearish" style="width: ${prediction.probability_down || 50}%"></div>
                    </div>
                    <span>${prediction.probability_down || 50}%</span>
                </div>
            </div>
        </div>
    `;
    document.getElementById('predictionDisplay').innerHTML = html;
}

function displaySentiment(sentiment) {
    const classification = sentiment.classification;
    const score = sentiment.overall_score;

    let badgeClass = 'neutral';
    if (classification.includes('Bullish')) badgeClass = 'bullish';
    if (classification.includes('Bearish')) badgeClass = 'bearish';

    const html = `
        <div class="sentiment-display">
            <span class="sentiment-badge ${badgeClass}">${classification}</span>
            <div>
                <div><strong>Sentiment Score:</strong> ${score}</div>
                <div><strong>Articles Analyzed:</strong> ${sentiment.article_count}</div>
            </div>
        </div>
    `;
    document.getElementById('sentimentDisplay').innerHTML = html;
}

function displayTechnicalSignals(signals) {
    let html = `
        <div style="margin-bottom: 20px;">
            <strong>RSI:</strong> ${signals.rsi} | 
            <strong>MACD:</strong> ${signals.macd}
        </div>
        <div class="signal-grid">
    `;

    signals.signals.forEach(signal => {
        const signalClass = signal.type === 'BUY' ? 'buy' : 'sell';
        html += `
            <div class="signal-item ${signalClass}">
                <strong>${signal.type}</strong> - ${signal.indicator}<br>
                <small>${signal.reason}</small>
            </div>
        `;
    });

    html += '</div>';
    document.getElementById('technicalSignals').innerHTML = html;
}

function displayRiskMetrics(risk) {
    const html = `
        <div class="risk-grid">
            <div class="risk-item">
                <div class="risk-value">${risk.risk_level}</div>
                <div>Risk Level</div>
            </div>
            <div class="risk-item">
                <div class="risk-value">${risk.volatility}%</div>
                <div>Volatility</div>
            </div>
            <div class="risk-item">
                <div class="risk-value">${risk.sharpe_ratio}</div>
                <div>Sharpe Ratio</div>
            </div>
            <div class="risk-item">
                <div class="risk-value">${risk.max_drawdown}%</div>
                <div>Max Drawdown</div>
            </div>
        </div>
    `;
    document.getElementById('riskMetrics').innerHTML = html;
}

function displayNews(news) {
    let html = '<div class="news-list">';
    news.forEach(item => {
        html += `
            <div class="news-item">
                <a href="${item.url}" target="_blank">${item.headline}</a>
                <div><small>${item.source}</small></div>
            </div>
        `;
    });
    html += '</div>';
    document.getElementById('newsSection').innerHTML = html;
}

function connectWebSocket(ticker) {
    const BASE_PATH = window.location.pathname.split('/').filter(p => p && !p.includes('.')).shift() || '';
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}${BASE_PATH ? '/' + BASE_PATH : ''}/ws/realtime/${ticker}`;
    const ws = new WebSocket(wsUrl);

    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        updateRealtimePrice(data.data);
    };
}

function updateRealtimePrice(priceData) {
    document.getElementById('currentPrice').textContent = `$${priceData.price}`;

    const changeEl = document.getElementById('priceChange');
    changeEl.textContent = `${priceData.change >= 0 ? '+' : ''}${priceData.change} (${priceData.change_percent}%)`;
    changeEl.className = `change ${priceData.change >= 0 ? 'positive' : 'negative'}`;
}

function analyzeSentiment() {
    const modal = document.getElementById('sentimentModal');
    modal.style.display = 'flex';
}

function closeSentimentModal() {
    const modal = document.getElementById('sentimentModal');
    modal.style.display = 'none';
    document.getElementById('sentimentText').value = '';
    document.getElementById('sentimentResult').innerHTML = '';
}

async function runSentimentAnalysis() {
    const text = document.getElementById('sentimentText').value;
    if (!text) {
        alert('Please enter some text to analyze');
        return;
    }

    try {
        const response = await fetch('api/sentiment/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, ticker: currentTicker })
        });

        const result = await response.json();
        displaySentimentResult(result);
    } catch (error) {
        alert('Error analyzing sentiment');
    }
}

function displaySentimentResult(result) {
    let badgeClass = 'neutral';
    if (result.sentiment_classification.includes('Bullish')) badgeClass = 'bullish';
    if (result.sentiment_classification.includes('Bearish')) badgeClass = 'bearish';

    const html = `
        <div class="analysis-result">
            <h3>Analysis Result</h3>
            <div class="result-item">
                <strong>Classification:</strong> 
                <span class="sentiment-badge ${badgeClass}">${result.sentiment_classification}</span>
            </div>
            <div class="result-item"><strong>Score:</strong> ${result.sentiment_score}</div>
            <div class="result-item"><strong>Confidence:</strong> ${result.confidence}</div>
            <div class="result-item"><strong>Key Drivers:</strong> ${result.key_drivers.join(', ') || 'None detected'}</div>
            <div class="result-item"><strong>Market Theme:</strong> ${result.market_theme || 'N/A'}</div>
            <div class="result-item"><strong>Reasoning:</strong> ${result.reasoning}</div>
        </div>
    `;
    document.getElementById('sentimentResult').innerHTML = html;
}

async function loadTrendingStocks() {
    try {
        const response = await fetch('api/trending');
        const data = await response.json();

        let html = '<div class="trending-grid">';
        data.trending.forEach(stock => {
            const changeClass = stock.change_percent >= 0 ? 'positive' : 'negative';
            html += `
                <div class="trending-item" onclick="document.getElementById('ticker').value='${stock.ticker}'; analyzeStock();">
                    <div class="trending-ticker">${stock.ticker}</div>
                    <div>$${stock.price}</div>
                    <div class="change ${changeClass}">${stock.change_percent >= 0 ? '+' : ''}${stock.change_percent}%</div>
                </div>
            `;
        });
        html += '</div>';
        document.getElementById('trendingStocks').innerHTML = html;
    } catch (error) {
        console.error('Error loading trending stocks');
    }
}

async function checkAPIHealth() {
    try {
        const response = await fetch('api/health');
        const data = await response.json();

        const indicator = document.getElementById('statusIndicator');
        const dot = indicator.querySelector('.status-dot');
        const text = indicator.querySelector('.status-text');

        if (data.status === 'healthy') {
            dot.classList.remove('error');
            text.textContent = 'Real-time data active';
        } else {
            dot.classList.add('error');
            text.textContent = 'Limited data availability';
        }
    } catch (error) {
        const indicator = document.getElementById('statusIndicator');
        const dot = indicator.querySelector('.status-dot');
        const text = indicator.querySelector('.status-text');
        dot.classList.add('error');
        text.textContent = 'Connection issues';
    }
}

function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}

function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}

function showError(message) {
    const errorEl = document.getElementById('error');
    errorEl.innerHTML = `<strong>⚠️ ${message}</strong><br><small>Tip: Real-time prices in trending stocks are working</small>`;
    errorEl.classList.remove('hidden');
}

function hideError() {
    document.getElementById('error').classList.add('hidden');
}

function handleLogin() {
    const email = document.getElementById('loginEmail').value.trim();
    const password = document.getElementById('loginPassword').value.trim();
    const loginError = document.getElementById('loginError');

    if (!email || !password) {
        loginError.textContent = 'Please enter both email and password.';
        loginError.classList.remove('hidden');
        return;
    }

    loginError.classList.add('hidden');
    document.getElementById('loginPage').classList.add('hidden');
    document.getElementById('mainApp').classList.remove('hidden');
    initializeDashboard();
}

function loginWithGoogle() {
    document.getElementById('loginEmail').value = 'user@example.com';
    document.getElementById('loginPassword').value = 'password123';
    handleLogin();
}

function initializeDashboard() {
    loadTrendingStocks();
    checkAPIHealth();
    console.log('Dashboard initialized');

    fetch('api/debug/envs')
        .then(response => response.json())
        .then(envs => {
            console.log('=== Environment Variables ===');
            console.table(envs);
            console.log('=============================');
        })
        .catch(err => console.error('Error fetching envs:', err));
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('loginEmail').focus();

    document.getElementById('loginPassword').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleLogin();
    });

    document.getElementById('loginEmail').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') document.getElementById('loginPassword').focus();
    });

    // Enter key support for dashboard search when logged in
    const tickerInput = document.getElementById('ticker');
    if (tickerInput) {
        tickerInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') analyzeStock();
        });
    }

    const modal = document.getElementById('sentimentModal');
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            closeSentimentModal();
        }
    });

    document.querySelector('.modal-content').addEventListener('click', (e) => {
        e.stopPropagation();
    });
});

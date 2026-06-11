const API_URL = 'http://127.0.0.1:8000';

document.addEventListener('DOMContentLoaded', () => {
    loadHistory();
    fetchFeatureImportance();

    const form = document.getElementById('prediction-form');
    form.addEventListener('submit', handlePredictionSubmit);
});

async function handlePredictionSubmit(e) {
    e.preventDefault();
    
    // Clear previous errors
    const errorMsg = document.getElementById('error-message');
    errorMsg.textContent = '';
    
    // UI Elements
    const btn = document.getElementById('predict-btn');
    const spinner = document.getElementById('btn-spinner');
    const btnText = btn.querySelector('span');
    const resultPlaceholder = document.getElementById('result-placeholder');
    const resultContent = document.getElementById('result-content');
    
    // Collect data
    const formData = new FormData(e.target);
    const data = {
        temperature: parseFloat(formData.get('temperature')),
        rh: parseFloat(formData.get('rh')),
        ws: parseFloat(formData.get('ws')),
        rain: parseFloat(formData.get('rain')),
        ffmc: parseFloat(formData.get('ffmc')),
        dmc: parseFloat(formData.get('dmc')),
        dc: parseFloat(formData.get('dc')),
        isi: parseFloat(formData.get('isi'))
    };

    // Validation (basic validation is also done via HTML5 required/min/max)
    if (data.temperature <= 0 || data.rh < 0 || data.rh > 100 || data.ws < 0 || data.rain < 0) {
        errorMsg.textContent = 'Please enter valid numerical ranges.';
        return;
    }

    try {
        // Show loading
        btn.disabled = true;
        btnText.textContent = 'Analyzing...';
        spinner.style.display = 'block';

        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            const errData = await response.json();
            throw new Error(errData.detail || 'Failed to get prediction');
        }

        const result = await response.json();
        
        // Update UI
        updateResultUI(result);
        
        // Save to History
        saveToHistory(result);

    } catch (error) {
        console.error('Error:', error);
        errorMsg.textContent = error.message === 'Failed to fetch' 
            ? 'Cannot connect to server. Is the backend running?' 
            : error.message;
    } finally {
        // Reset button
        btn.disabled = false;
        btnText.textContent = 'Predict Fire Risk';
        spinner.style.display = 'none';
    }
}

function updateResultUI(result) {
    const placeholder = document.getElementById('result-placeholder');
    const content = document.getElementById('result-content');
    
    const predText = document.getElementById('prediction-text');
    const confText = document.getElementById('confidence-text');
    const riskText = document.getElementById('risk-level-text');
    
    placeholder.style.display = 'none';
    content.style.display = 'block';
    
    // Set prediction
    if (result.prediction === 'Fire') {
        predText.innerHTML = '🔥 FIRE DETECTED';
        predText.className = 'prediction-status status-fire';
    } else {
        predText.innerHTML = '✅ NO FIRE DETECTED';
        predText.className = 'prediction-status status-safe';
    }
    
    // Set Confidence
    confText.textContent = `${result.confidence}%`;
    
    // Set Risk Level
    riskText.textContent = result.risk_level;
    riskText.className = 'risk-badge';
    if (result.risk_level === 'Low Risk') riskText.classList.add('risk-low');
    else if (result.risk_level === 'Medium Risk') riskText.classList.add('risk-medium');
    else if (result.risk_level === 'High Risk') riskText.classList.add('risk-high');
}

function saveToHistory(result) {
    let history = JSON.parse(localStorage.getItem('fireHistory')) || [];
    
    const newEntry = {
        date: new Date().toLocaleString(),
        prediction: result.prediction,
        risk: result.risk_level,
        confidence: result.confidence
    };
    
    history.unshift(newEntry); // Add to beginning
    if (history.length > 5) history = history.slice(0, 5); // Keep last 5
    
    localStorage.setItem('fireHistory', JSON.stringify(history));
    loadHistory();
}

function loadHistory() {
    const historyList = document.getElementById('history-list');
    const history = JSON.parse(localStorage.getItem('fireHistory')) || [];
    
    if (history.length === 0) {
        historyList.innerHTML = '<li class="empty-history">No past predictions found.</li>';
        return;
    }
    
    historyList.innerHTML = '';
    history.forEach(item => {
        const li = document.createElement('li');
        li.className = 'history-item';
        
        const isFire = item.prediction === 'Fire';
        const predClass = isFire ? 'hist-fire' : 'hist-safe';
        
        let riskClass = '';
        if (item.risk === 'Low Risk') riskClass = 'risk-low';
        else if (item.risk === 'Medium Risk') riskClass = 'risk-medium';
        else if (item.risk === 'High Risk') riskClass = 'risk-high';

        li.innerHTML = `
            <div class="hist-date">${item.date}</div>
            <div class="hist-pred ${predClass}">${item.prediction} (${item.confidence}%)</div>
            <div class="hist-risk ${riskClass}">${item.risk}</div>
        `;
        historyList.appendChild(li);
    });
}

async function fetchFeatureImportance() {
    let features = null;
    try {
        const response = await fetch(`${API_URL}/feature-importance`);
        if (response.ok) {
            features = await response.json();
        }
    } catch (e) {
        console.warn('Backend not available for feature importance. Using fallback data.');
    }

    // Fallback data if backend is not running yet
    if (!features) {
        features = {
            "FFMC": 0.25,
            "ISI": 0.20,
            "Temperature": 0.15,
            "RH": 0.12,
            "DMC": 0.10,
            "DC": 0.08,
            "Ws": 0.06,
            "Rain": 0.04
        };
    }

    renderFeatureChart(features);
}

function renderFeatureChart(data) {
    const container = document.getElementById('chart-container');
    container.innerHTML = '';

    // Find max value to scale the bars
    const maxVal = Math.max(...Object.values(data));

    for (const [key, val] of Object.entries(data)) {
        // Calculate percentage for width
        const widthPercent = (val / maxVal) * 100;
        const displayVal = (val * 100).toFixed(1) + '%';

        const row = document.createElement('div');
        row.className = 'chart-row';
        
        row.innerHTML = `
            <div class="chart-label">${key}</div>
            <div class="chart-bar-container">
                <div class="chart-bar" style="width: 0%"></div>
            </div>
            <div class="chart-value">${displayVal}</div>
        `;
        
        container.appendChild(row);

        // Animate the bar after appending
        setTimeout(() => {
            row.querySelector('.chart-bar').style.width = `${widthPercent}%`;
        }, 100);
    }
}

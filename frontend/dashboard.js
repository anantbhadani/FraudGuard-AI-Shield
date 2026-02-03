const API_URL = 'http://localhost:5000';
let currentCurrency = '₹';

// Handle Country/Currency Switch
const countrySelector = document.getElementById('country-selector');
const countryFlag = document.getElementById('country-flag');

countrySelector.addEventListener('change', (e) => {
    const option = e.target.options[e.target.selectedIndex];
    currentCurrency = option.getAttribute('data-currency');
    const countryCode = e.target.value;

    // Update Flag (using flagcdn)
    countryFlag.src = `https://flagcdn.com/w40/${countryCode === 'eu' ? 'eu' : countryCode}.png`;

    // Refresh UI with new currency
    fetchTransactions();
});

// Initialize Chart
const ctx = document.getElementById('riskChart').getContext('2d');
let riskChart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: [],
        datasets: [{
            label: 'Risk Score (%)',
            data: [],
            borderColor: '#6366f1',
            backgroundColor: 'rgba(99, 102, 241, 0.1)',
            fill: true,
            tension: 0.4
        }]
    },
    options: {
        responsive: true,
        plugins: {
            legend: { display: false }
        },
        scales: {
            y: {
                beginAtZero: true,
                max: 100,
                grid: { color: 'rgba(255, 255, 255, 0.05)' }
            },
            x: {
                grid: { display: false }
            }
        }
    }
});

// Global state to persist history
let allTransactions = JSON.parse(localStorage.getItem('transactionHistory')) || [];
window.latestTransactions = {};

// Populate lookup map on startup
allTransactions.forEach(t => window.latestTransactions[t.id] = t);

// Fetch Live Transactions
async function fetchTransactions() {
    try {
        const response = await fetch(`${API_URL}/stream`);
        const data = await response.json();

        let hasNew = false;
        // Merge new transactions, avoiding duplicates
        data.forEach(txn => {
            if (!allTransactions.find(t => t.id === txn.id)) {
                allTransactions.unshift(txn); // Prepend new ones
                window.latestTransactions[txn.id] = txn;
                hasNew = true;
            }
        });

        // Limit history to 100 for performance and persistence
        if (allTransactions.length > 100) {
            allTransactions = allTransactions.slice(0, 100);
        }

        if (hasNew) {
            localStorage.setItem('transactionHistory', JSON.stringify(allTransactions));
        }

        updateLogs(allTransactions);
        updateChart(data);
    } catch (err) {
        console.error('Backend not running? Ensure app.py is active.', err);
    }
}

function updateLogs(transactions) {
    const logsList = document.getElementById('transaction-logs');
    logsList.innerHTML = '';

    transactions.forEach(txn => {
        const logItem = document.createElement('div');
        logItem.className = `log-item ${txn.is_suspicious ? 'suspicious' : ''}`;

        logItem.innerHTML = `
            <div class="log-info">
                <div class="log-amount">${currentCurrency}${txn.transaction_amount.toLocaleString()}</div>
                <span>${txn.id} • ${txn.device_type === 0 ? 'Mobile' : (txn.device_type === 1 ? 'Web' : 'API')}</span>
            </div>
            <div class="log-actions">
                <div class="log-risk" style="color: ${txn.is_suspicious ? '#ef4444' : '#10b981'}">
                    ${txn.risk_score}% Risk
                </div>
                <button class="btn-view-more" onclick="showTransactionDetails('${txn.id}')">View More</button>
            </div>
        `;
        logsList.appendChild(logItem);
    });
}

// Global function to show modal
window.showTransactionDetails = (txnId) => {
    const txn = window.latestTransactions[txnId];
    if (!txn) return;

    const modal = document.getElementById('details-modal');
    const content = document.getElementById('modal-details-content');

    content.innerHTML = `
        <div class="detail-row">
            <span class="detail-label">Transaction ID</span>
            <span class="detail-value">${txn.id}</span>
        </div>
        <div class="detail-row">
            <span class="detail-label">User ID</span>
            <span class="detail-value">${txn.user_id}</span>
        </div>
        <div class="detail-row">
            <span class="detail-label">Amount</span>
            <span class="detail-value">${currentCurrency}${txn.transaction_amount.toLocaleString()}</span>
        </div>
        <div class="detail-row">
            <span class="detail-label">Time (Hour)</span>
            <span class="detail-value">${txn.transaction_hour}:00</span>
        </div>
        <div class="detail-row">
            <span class="detail-label">Device Type</span>
            <span class="detail-value">${txn.device_type === 0 ? 'Mobile' : (txn.device_type === 1 ? 'Web' : 'API')}</span>
        </div>
        <div class="detail-row">
            <span class="detail-label">Location Change</span>
            <span class="detail-value">${txn.location_change ? 'Yes 🚩' : 'No'}</span>
        </div>
        <div class="detail-row">
            <span class="detail-label">Risk Level</span>
            <span class="detail-value" style="color: ${txn.is_suspicious ? '#ef4444' : '#10b981'}">
                ${txn.risk_score}% (${txn.is_suspicious ? 'Suspicious' : 'Safe'})
            </span>
        </div>
        <div class="detail-row">
            <span class="detail-label">AI Score</span>
            <span class="detail-value">${txn.details.ai_intelligence}%</span>
        </div>
        <div class="detail-row">
            <span class="detail-label">Rule Flags</span>
            <span class="detail-value">${txn.details.rule_flags}%</span>
        </div>
        
        <div class="detail-reasoning">
            <strong>AI Logic Breakdown:</strong>
            <p>${txn.reasoning}</p>
        </div>
    `;

    modal.classList.remove('hidden');
    lucide.createIcons();
};

// Close modal logic
document.getElementById('close-modal').onclick = () => {
    document.getElementById('details-modal').classList.add('hidden');
};

// Close on click outside
window.onclick = (event) => {
    const modal = document.getElementById('details-modal');
    if (event.target == modal) {
        modal.classList.add('hidden');
    }
};

function updateChart(transactions) {
    const now = new Date();
    const timeLabel = `${now.getHours()}:${now.getMinutes()}:${now.getSeconds()}`;

    const avgRisk = transactions.reduce((acc, curr) => acc + curr.risk_score, 0) / transactions.length;

    riskChart.data.labels.push(timeLabel);
    riskChart.data.datasets[0].data.push(avgRisk);

    if (riskChart.data.labels.length > 10) {
        riskChart.data.labels.shift();
        riskChart.data.datasets[0].data.shift();
    }

    riskChart.update();

    // Update top stats
    document.getElementById('avg-risk').innerText = `${avgRisk.toFixed(1)}%`;
}

// Handle Manual Prediction
document.getElementById('prediction-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const btn = e.target.querySelector('button');
    btn.innerText = 'Analyzing...';

    const payload = {
        user_id: document.getElementById('user-id').value,
        transaction_amount: parseFloat(document.getElementById('txn-amount').value),
        transaction_hour: new Date().getHours(),
        location_change: parseInt(document.getElementById('txn-location').value),
        device_type: parseInt(document.getElementById('txn-device').value),
        status: document.getElementById('txn-status').value
    };

    try {
        const response = await fetch(`${API_URL}/predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const result = await response.json();

        const resultDiv = document.getElementById('prediction-result');
        resultDiv.classList.remove('hidden', 'safe', 'fraud');
        resultDiv.classList.add(result.is_suspicious ? 'fraud' : 'safe');

        resultDiv.innerHTML = `
            <h4>Result: ${result.is_suspicious ? 'SUSPICIOUS' : 'TRUSTED'}</h4>
            <p>Risk Score: ${result.risk_score}% | AI Analysis: ${result.details.ai_intelligence}% | Rule Flags: ${result.details.rule_flags}%</p>
            <div class="xai-reasoning">
                <strong>AI Reasoning:</strong> ${result.reasoning}
            </div>
            ${result.details.behavioral_alert ? '<p class="behavior-warning" style="color: #ef4444; font-weight: bold; margin-top: 10px;">⚠️ SUDDEN BEHAVIORAL CHANGE DETECTED</p>' : ''}
        `;
    } catch (err) {
        alert('Backend Error: Make sure app.py is running on port 5000');
    } finally {
        btn.innerText = 'Analyze Risk';
    }
});

// CSV Upload Logic
document.getElementById('csv-upload').addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const status = document.getElementById('upload-status');
    status.innerText = 'Training AI...';

    const formData = new FormData();
    formData.append('file', file);

    try {
        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            body: formData
        });
        const result = await response.json();
        status.innerText = result.status;
        alert('AI Training Complete on New Dataset!');
        fetchTransactions();
    } catch (err) {
        status.innerText = 'Upload failed';
        alert('Error uploading dataset');
    }
});

// Auto-refresh every 5 seconds
setInterval(fetchTransactions, 5000);
fetchTransactions();

document.getElementById('refresh-btn').onclick = fetchTransactions;

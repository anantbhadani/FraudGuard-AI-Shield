# Startup Script for Online Payment Fraud Detection System

echo "------------------------------------------------"
echo "Initializing FraudGuard AI Protection System..."
echo "------------------------------------------------"

# Start Frontend (Simple way: open index.html in default browser)
Start-Process ".\frontend\index.html"

# Start Backend
echo "[System] Starting Python ML Backend on http://localhost:5000..."
python app.py

from flask import Flask, request, jsonify
from flask_cors import CORS
from fraud_detection import FraudDetector
import pandas as pd
import random
import time

app = Flask(__name__)
CORS(app)

detector = FraudDetector()
detector.train()

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and file.filename.endswith('.csv'):
        df = pd.read_csv(file)
        detector.train(df)
        return jsonify({'status': 'AI Trained successfully with new history'})
    
    return jsonify({'error': 'Invalid file format'}), 400

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    result = detector.predict(data)
    return jsonify(result)

@app.route('/stream', methods=['GET'])
def stream():
    # Fetch real records from the uploaded/loaded dataset
    samples = detector.get_sample_records(5)
    
    # If no data is loaded yet, generate some temporary ones
    if not samples:
        for _ in range(5):
            samples.append({
                'transaction_amount': round(random.uniform(50, 6000), 2),
                'transaction_hour': random.randint(0, 23),
                'location_change': random.choice([0, 1]),
                'device_type': random.choice([0, 1, 2]),
                'user_id': f"user_{random.randint(1, 50)}"
            })

    results = []
    for txn in samples:
        # Add a unique ID for the frontend display
        txn['id'] = f"TXN-{random.randint(10000, 99999)}"
        res = detector.predict(txn)
        txn.update(res)
        results.append(txn)
    
    return jsonify(results)

if __name__ == '__main__':
    app.run(port=5000)

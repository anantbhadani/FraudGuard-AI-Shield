import os
from pathlib import Path
import pandas as pd
from flask import Flask,request,jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from fraud_detection import FraudDetector

app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=5*1024*1024
CORS(app,resources={r"/*":{"origins":[x.strip() for x in os.getenv("CORS_ORIGINS","*").split(",")]}})
detector=FraudDetector()
detector.train(Path(__file__).resolve().parent/"dirty_transaction_history.csv")

@app.errorhandler(413)
def too_large(_): return jsonify({"error":"CSV exceeds 5 MB limit."}),413

@app.get("/health")
def health(): return jsonify({"status":"ok","model_loaded":detector.is_trained,"training_rows":len(detector.training_data)})

@app.get("/metrics")
def metrics(): return jsonify(detector.metrics)

@app.post("/predict")
def predict():
    if not request.is_json: return jsonify({"error":"Content-Type must be application/json."}),400
    try: return jsonify(detector.predict(request.get_json(silent=True)))
    except ValueError as e: return jsonify({"error":str(e)}),400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error":"Prediction failed; inspect server logs."}),500

@app.post("/feedback")
def feedback():
    if not request.is_json: return jsonify({"error":"JSON required."}),400
    body=request.get_json(silent=True)
    if not isinstance(body,dict) or body.get("decision")!="legitimate": return jsonify({"error":"Only explicit legitimate feedback is accepted."}),400
    try: return jsonify(detector.confirm_legitimate(body.get("transaction")))
    except ValueError as e: return jsonify({"error":str(e)}),400

@app.post("/upload")
def upload():
    if "file" not in request.files: return jsonify({"error":"No file part."}),400
    f=request.files["file"]
    if not f.filename: return jsonify({"error":"No file selected."}),400
    if Path(secure_filename(f.filename)).suffix.lower()!=".csv": return jsonify({"error":"Only CSV uploads are supported."}),400
    try:
        frame=pd.read_csv(f); report=detector.train(frame)
        return jsonify({"status":"Model trained and validated.","training_rows":len(detector.training_data),"metrics":report})
    except (ValueError,pd.errors.ParserError,UnicodeDecodeError) as e: return jsonify({"error":str(e)}),400
    except Exception:
        app.logger.exception("Training failed")
        return jsonify({"error":"Training failed; previous active model retained."}),500

@app.get("/stream")
def stream():
    # Historical demo samples, not a real payment-network stream.
    rows=detector.get_sample_records(5); out=[]
    for row in rows:
        row["id"]=row.pop("record_id","HIST-UNKNOWN"); row.setdefault("user_id","unknown")
        row.setdefault("transaction_hour",12); row.update(detector.predict(row)); out.append(row)
    return jsonify(out)

if __name__=="__main__": app.run(host="0.0.0.0",port=int(os.getenv("PORT",5000)),debug=False)

import pandas as pd
import pytest
from fraud_detection import FraudDetector
from app import app

@pytest.fixture
def client():
    app.config["TESTING"]=True
    return app.test_client()

def test_train_metrics():
    m=FraudDetector(); report=m.train(m.create_dummy_data(300))
    assert m.is_trained and report["test_rows"]>0
    assert 0<=report["precision"]<=1 and len(report["confusion_matrix"])==2

def test_prediction_is_bounded_and_does_not_self_trust():
    m=FraudDetector(); m.train(m.create_dummy_data(300))
    r=m.predict({"user_id":"x","transaction_amount":100,"location_change":0,"device_type":0})
    assert 0<=r["risk_score"]<=100 and 0<=r["details"]["rule_flags"]<=100
    assert "x" not in m.user_history

@pytest.mark.parametrize("p", [{}, {"user_id":"x","transaction_amount":-1,"location_change":0,"device_type":0},
 {"user_id":"x","transaction_amount":"NaN","location_change":0,"device_type":0},
 {"user_id":"x","transaction_amount":10,"location_change":4,"device_type":0},
 {"user_id":"x","transaction_amount":10,"location_change":0,"device_type":8},
 {"user_id":"x","transaction_amount":10,"location_change":0,"device_type":0,"status":"bad"}])
def test_bad_payload(p):
    with pytest.raises(ValueError): FraudDetector().validate_transaction(p)

def test_training_schema_and_labels():
    with pytest.raises(ValueError,match="Missing required"): FraudDetector().train(pd.DataFrame({"x":[1,2]}))
    d=FraudDetector().create_dummy_data(100); d["is_fraud"]=0
    with pytest.raises(ValueError,match="both binary"): FraudDetector().train(d)

def test_api_rejects_bad_input(client):
    assert client.post("/predict",data="bad",content_type="text/plain").status_code==400
    assert client.post("/predict",json={"transaction_amount":-1}).status_code==400

def test_health(client):
    r=client.get("/health"); assert r.status_code==200 and r.json["model_loaded"]

def test_feedback_requires_legitimate(client):
    assert client.post("/feedback",json={"decision":"fraud","transaction":{}}).status_code==400

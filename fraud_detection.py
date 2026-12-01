import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.ensemble import IsolationForest
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_auc_score, average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from pathlib import Path

FEATURES = ["transaction_amount", "location_change", "device_type", "status_n"]
STATUS = {"Success": 0, "Failed": 1, "Pending": 2}

class FraudDetector:
    def __init__(self):
        self.xgb_model = self.iso_forest = self.scaler = None
        self.is_trained = False
        self.training_data = None
        self.user_history = {}  # only confirmed legitimate transactions
        self.metrics = {}

    def create_dummy_data(self, n_samples=2000):
        rng = np.random.default_rng(42)
        amount = rng.uniform(10, 10000, n_samples)
        loc = rng.choice([0, 1], n_samples, p=[.85, .15])
        device = rng.choice([0, 1, 2], n_samples)
        status = rng.choice(list(STATUS), n_samples, p=[.85, .08, .07])
        p = np.clip(.015 + .52*loc + .22*(device == 2) + .18*(amount > 8000) + .08*(status == "Failed"), 0, .95)
        return pd.DataFrame({"user_id":[f"demo_{i%100}" for i in range(n_samples)], "transaction_amount":amount,
            "location_change":loc, "device_type":device, "status":status, "is_fraud":(rng.random(n_samples)<p).astype(int)})

    @staticmethod
    def normalise(data):
        if not isinstance(data, pd.DataFrame): raise ValueError("Training data must be a DataFrame.")
        required={"transaction_amount","location_change","device_type","is_fraud"}
        missing=required-set(data.columns)
        if missing: raise ValueError("Missing required columns: "+", ".join(sorted(missing)))
        if len(data)<20: raise ValueError("At least 20 rows are required.")
        df=data.copy()
        df["transaction_amount"]=pd.to_numeric(df["transaction_amount"],errors="coerce")
        df.loc[~np.isfinite(df["transaction_amount"]), "transaction_amount"]=np.nan
        if df["transaction_amount"].isna().all(): raise ValueError("No valid transaction amounts.")
        if (df["transaction_amount"].dropna()<0).any(): raise ValueError("Amounts cannot be negative.")
        df["transaction_amount"]=df["transaction_amount"].fillna(df["transaction_amount"].median())
        for col, allowed in [("location_change",{0,1}),("device_type",{0,1,2})]:
            v=pd.to_numeric(df[col],errors="coerce")
            if v.isna().any() or not set(v.unique()).issubset(allowed): raise ValueError(f"Invalid {col}.")
            df[col]=v.astype(int)
        if "status" in df:
            if df["status"].isna().any() or not set(df["status"].astype(str)).issubset(STATUS): raise ValueError("Invalid status.")
            df["status_n"]=df["status"].map(STATUS).astype(int)
        else: df["status_n"]=0
        y=pd.to_numeric(df["is_fraud"],errors="coerce")
        if y.isna().any() or not set(y.unique()).issubset({0,1}) or y.nunique()!=2: raise ValueError("is_fraud must contain both binary classes 0 and 1.")
        df["is_fraud"]=y.astype(int)
        return df

    def train(self, source="dirty_transaction_history.csv"):
        if isinstance(source,(str,Path)):
            try: raw=pd.read_csv(source)
            except FileNotFoundError: raw=self.create_dummy_data()
        else: raw=source
        df=self.normalise(raw); X=df[FEATURES]; y=df["is_fraud"]
        if int(y.value_counts().min()) < 2: raise ValueError("At least two examples from each target class are required.")
        Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
        scaler=StandardScaler(); xtr=scaler.fit_transform(Xtr); xte=scaler.transform(Xte)
        model=xgb.XGBClassifier(n_estimators=120,max_depth=4,learning_rate=.08,subsample=.9,colsample_bytree=.9,
            objective="binary:logistic",eval_metric="logloss",random_state=42,n_jobs=2)
        model.fit(xtr,ytr)
        iso=IsolationForest(contamination="auto",random_state=42,n_estimators=150).fit(xtr)
        pred=model.predict(xte); probs=model.predict_proba(xte)[:,1]
        metrics={"test_rows":int(len(yte)),"accuracy":round(float(accuracy_score(yte,pred)),4),
            "precision":round(float(precision_score(yte,pred,zero_division=0)),4),
            "recall":round(float(recall_score(yte,pred,zero_division=0)),4),
            "f1":round(float(f1_score(yte,pred,zero_division=0)),4),
            "confusion_matrix":confusion_matrix(yte,pred,labels=[0,1]).tolist()}
        if yte.nunique()==2:
            metrics["roc_auc"]=round(float(roc_auc_score(yte,probs)),4)
            metrics["pr_auc"]=round(float(average_precision_score(yte,probs)),4)
        # Swap active model only after all fitting succeeds.
        self.scaler,self.xgb_model,self.iso_forest=scaler,model,iso
        self.training_data=df.reset_index(drop=True); self.metrics=metrics; self.is_trained=True
        return metrics

    def validate_transaction(self, d):
        if not isinstance(d,dict): raise ValueError("JSON body must be an object.")
        missing={"transaction_amount","location_change","device_type"}-set(d)
        if missing: raise ValueError("Missing fields: "+", ".join(sorted(missing)))
        try: amount=float(d["transaction_amount"]); loc=int(d["location_change"]); device=int(d["device_type"])
        except (ValueError,TypeError): raise ValueError("Amount, location and device must be valid numbers.")
        if not np.isfinite(amount) or amount<0: raise ValueError("Amount must be finite and non-negative.")
        if loc not in (0,1): raise ValueError("location_change must be 0 or 1.")
        if device not in (0,1,2): raise ValueError("device_type must be 0, 1 or 2.")
        status=d.get("status","Success")
        if status not in STATUS: raise ValueError("status must be Success, Failed or Pending.")
        user=str(d.get("user_id","")).strip()
        if not user or len(user)>128: raise ValueError("user_id is required (max 128 characters).")
        return {**d,"user_id":user,"transaction_amount":amount,"location_change":loc,"device_type":device,"status":status}

    def get_sample_records(self,n=5):
        if self.training_data is None or self.training_data.empty: return []
        s=self.training_data.sample(n=min(max(int(n),0),len(self.training_data)),random_state=42).copy()
        s["record_id"]=[f"HIST-{i}" for i in s.index]
        return s.to_dict("records")

    def confirm_legitimate(self, data):
        t=self.validate_transaction(data)
        self.user_history[t["user_id"]]={"device_type":t["device_type"],"location_change":t["location_change"]}
        return {"status":"trusted_baseline_updated","user_id":t["user_id"]}

    def predict(self,data):
        if not self.is_trained: self.train()
        t=self.validate_transaction(data); prior=self.user_history.get(t["user_id"])
        row=pd.DataFrame([{"transaction_amount":t["transaction_amount"],"location_change":t["location_change"],
            "device_type":t["device_type"],"status_n":STATUS[t["status"]]}],columns=FEATURES)
        scaled=self.scaler.transform(row)
        px=float(self.xgb_model.predict_proba(scaled)[0][1])
        anomaly=float(1/(1+np.exp(np.clip(5*float(self.iso_forest.decision_function(scaled)[0]),-60,60))))
        rule=0.; behavioral=False; reasons=[]
        if t["status"]=="Failed": rule+=.2; reasons.append("Failed transaction status.")
        if t["location_change"]: rule+=.25; reasons.append("Location-change flag is set.")
        if prior:
            if t["device_type"]!=prior["device_type"]: rule+=.3; behavioral=True; reasons.append("Device differs from last confirmed legitimate transaction.")
            if t["location_change"]: rule+=.25; behavioral=True
        rule=min(rule,1.); risk=float(np.clip(.65*(.7*px+.3*anomaly)+.35*rule,0,1))
        if px>.7: reasons.append(f"XGBoost fraud-class score: {px*100:.1f}%.")
        if anomaly>.65: reasons.append("Isolation Forest detected an unusual pattern.")
        if t["transaction_amount"]>=5000: reasons.append("High-value transaction (demo threshold 5,000).")
        return {"risk_score":round(risk*100,2),"is_suspicious":bool(risk>=.4 or (behavioral and risk>=.35)),
            "reasoning":" ".join(reasons) or "No configured high-risk signals were detected.",
            "details":{"ai_intelligence":round(px*100,2),"anomaly_score":round(anomaly*100,2),
                "rule_flags":round(rule*100,2),"behavioral_alert":behavioral,
                "model_note":"Prototype risk indicators; not calibrated fraud probabilities."}}

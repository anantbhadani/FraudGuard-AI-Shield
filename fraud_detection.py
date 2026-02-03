import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
import xgboost as xgb

class FraudDetector:
    def __init__(self):
        self.xgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.1)
        self.iso_forest = IsolationForest(contamination=0.05, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        self.user_history = {} 
        self.training_data = None 
        self.status_map = {'Success': 0, 'Failed': 1, 'Pending': 2} # Encode categorical status

    def create_dummy_data(self, n_samples=2000):
        np.random.seed(42)
        data = {
            'transaction_amount': np.random.uniform(10, 10000, n_samples),
            'transaction_hour': np.random.randint(0, 24, n_samples),
            'location_change': np.random.choice([0, 1], n_samples, p=[0.85, 0.15]),
            'device_type': np.random.choice([0, 1, 2], n_samples), 
            'is_fraud': np.zeros(n_samples)
        }
        df = pd.DataFrame(data)
        
        # LOGIC: Sudden Change = Suspicious
        # 1. Any location change is inherently suspicious
        df.loc[df['location_change'] == 1, 'is_fraud'] = np.random.choice([0, 1], len(df[df['location_change'] == 1]), p=[0.2, 0.8])
        
        # 2. Device Type 2 (API/Unknown) is higher risk
        df.loc[df['device_type'] == 2, 'is_fraud'] = np.random.choice([0, 1], len(df[df['device_type'] == 2]), p=[0.4, 0.6])
        
        # 3. Both together = Guaranteed Suspicion
        both_mask = (df['location_change'] == 1) & (df['device_type'] == 2)
        df.loc[both_mask, 'is_fraud'] = 1
        
        # 4. High amounts still play a role
        df.loc[df['transaction_amount'] > 8000, 'is_fraud'] = 1
        return df

    def preprocess(self, df):
        # 1. Handle NULL/Missing values (Imputation)
        # Fill missing amounts with the median to avoid skewing logic
        if 'transaction_amount' in df.columns:
            df['transaction_amount'] = df['transaction_amount'].fillna(df['transaction_amount'].median())
        
        # 2. Handle Categorical Status
        if 'status' in df.columns:
            df['status_n'] = df['status'].map(self.status_map).fillna(0).astype(int)
        else:
            df['status_n'] = 0 # Default to Success
            
        return df

    def train(self, data_source='dirty_transaction_history.csv'):
        if isinstance(data_source, str):
            try:
                df = pd.read_csv(data_source)
                print(f"Learning from provided dataset: {data_source}")
            except:
                print("Dataset not found, creating synthetic context...")
                df = self.create_dummy_data()
        else:
            df = data_source

        # Clean the data before training
        df = self.preprocess(df)

        # Feature selection (Now includes status_n)
        features = ['transaction_amount', 'location_change', 'device_type', 'status_n']
        X = df[features]
        y = df['is_fraud']
        
        X_scaled = self.scaler.fit_transform(X)
        self.xgb_model.fit(X_scaled, y)
        self.iso_forest.fit(X_scaled)
        self.training_data = df.copy() 
        self.is_trained = True

    def get_sample_records(self, n=5):
        if self.training_data is not None:
            # Sample real records from the dataset
            samples = self.training_data.sample(n).to_dict('records')
            return samples
        return []

    def predict(self, transaction_data):
        if not self.is_trained:
            self.train()
        
        user_id = transaction_data.get('user_id', 'unknown')
        last_txn = self.user_history.get(user_id)
        
        # Preprocess the single input
        df_input = pd.DataFrame([transaction_data])
        df_input = self.preprocess(df_input)
        
        # Core features for the ML models
        pred_features = ['transaction_amount', 'location_change', 'device_type', 'status_n']
        X_scaled = self.scaler.transform(df_input[pred_features])
        
        # 1. ML-Based Scores
        prob_xgb = float(self.xgb_model.predict_proba(X_scaled)[0][1])
        score_iso = float(self.iso_forest.decision_function(X_scaled)[0])
        risk_iso = 1 / (1 + np.exp(5 * score_iso)) 
        
        # 2. Rule-Based Score + Behavioral Analysis
        rule_risk = 0.0
        behavioral_alert = False
        
        # New Rule: Failed Transactions are risky but not always fraud
        if transaction_data.get('status') == 'Failed':
            rule_risk += 0.2
            
        if last_txn:
            # Check for sudden device or location change for SAME user
            if transaction_data.get('location_change') == 1 and last_txn.get('location_change') == 0:
                rule_risk += 0.6 # Increased from 0.4
                behavioral_alert = True
            if transaction_data.get('device_type') != last_txn.get('device_type'):
                rule_risk += 0.5 # Increased from 0.3
                behavioral_alert = True
        
        # General rule flags
        if transaction_data.get('location_change') == 1:
            rule_risk += 0.2
            
        # 3. Final Score
        # If behavioral change is detected, we give more weight to rules
        ml_weight = 0.4 if behavioral_alert else 0.6
        rule_weight = 0.6 if behavioral_alert else 0.4
        
        hybrid_risk = ((prob_xgb * 0.7 + risk_iso * 0.3) * ml_weight) + (rule_risk * rule_weight)
        
        # If a sudden behavioral change is detected, it should be hard to trust
        is_suspicious = bool(hybrid_risk > 0.40)
        if behavioral_alert and hybrid_risk > 0.35:
            is_suspicious = True
            
        hybrid_risk = min(hybrid_risk, 1.0)
        
        # Update user history
        self.user_history[user_id] = transaction_data
        
        # 4. Generate XAI Reasoning (Plain English)
        reasons = []
        if behavioral_alert:
            reasons.append("Sudden change in device or location compared to your last session.")
        if rule_risk > 0.5:
            reasons.append("Critical security rules triggered (unrecognized patterns).")
        if prob_xgb > 0.7:
            reasons.append(f"AI detected a {round(prob_xgb*100)}% match with known historical fraud patterns.")
        if risk_iso > 0.6:
            reasons.append("This transaction is a mathematical outlier (completely unique/unseen behavior).")
        if transaction_data.get('transaction_amount') > 5000:
            reasons.append(f"High-value transaction detected (Exceeds normal spending thresholds).")
            
        reasoning_msg = " ".join(reasons) if reasons else "Transaction aligns with normal behavioral patterns."

        return {
            'risk_score': float(round(hybrid_risk * 100, 2)),
            'is_suspicious': is_suspicious,
            'reasoning': reasoning_msg,
            'details': {
                'ai_intelligence': float(round(prob_xgb * 100, 2)),
                'rule_flags': float(round(rule_risk * 100, 2)),
                'behavioral_alert': behavioral_alert
            }
        }

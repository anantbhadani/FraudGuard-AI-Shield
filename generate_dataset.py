import pandas as pd
import numpy as np

def generate_realistic_history(n_users=50, txns_per_user=20, filename='dirty_transaction_history.csv'):
    np.random.seed(42)
    data = []
    
    for user_id in range(1, n_users + 1):
        avg_amount = np.random.uniform(50, 500)
        preferred_device = np.random.choice([0, 1])
        
        for t in range(txns_per_user):
            amount = np.random.normal(avg_amount, avg_amount * 0.2)
            device = preferred_device if np.random.random() < 0.9 else (1 - preferred_device)
            loc_change = 0
            is_fraud = 0
            status = 'Success'
            
            # Inject Messy Data (Nulls & Failures)
            roll = np.random.random()
            if roll < 0.05:
                amount = np.nan # Null value simulation
            elif roll < 0.10:
                status = 'Failed'
                is_fraud = 0 # Failed txns usually aren't fraud in this context
            elif roll < 0.15:
                status = 'Pending'
            
            # Inject Fraud
            if status == 'Success':
                if np.random.random() < 0.05:
                    amount = avg_amount * 15
                    loc_change = 1
                    is_fraud = 1
                elif np.random.random() < 0.05:
                    device = 2
                    loc_change = 1
                    is_fraud = 1
                
            data.append({
                'user_id': f"user_{user_id}",
                'transaction_amount': round(amount, 2) if not np.isnan(amount) else np.nan,
                'location_change': loc_change,
                'device_type': device,
                'status': status,
                'is_fraud': is_fraud
            })
            
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)
    print(f"Dataset generated: {filename} ({len(df)} records with messy data)")

if __name__ == "__main__":
    generate_realistic_history()


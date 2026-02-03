# 🎯 Running & Presenting FraudGuard AI

Follow this guide to successfully launch the project and perform a professional demonstration for your guide.

---

## 🚀 How to Launch

1. **Start the Launcher**: Right-click `start_project.ps1` and select **"Run with PowerShell"**.
2. **Train the AI**: Once the dashboard opens, click **"Upload History (.csv)"** in the sidebar and select `transaction_history.csv`. 
   * *Talking Point*: "This step simulates the bank feeding historical data into the AI to build its intelligence."

---

## 🧪 Professional Demo Scenarios

### 1. The "Whale" Transaction (Anomaly Detection)
* **Input**: User: `Anant`, Amount: `500000`, Location: `No`, Device: `Mobile`.
* **Result**: `SUSPICIOUS`
* **XAI Reasoning**: "High-value transaction detected (Exceeds normal spending thresholds)."
* **Explanation**: *"Even with correct credentials, the AI identifies this as an outlier because it deviates significantly from standard user behavior."*

### 2. The "Account Takeover" (Behavioral Shift)
* **Step A**: Input User: `User_A`, Amount: `500`, Location: `No`, Device: `Mobile`. (Result: **TRUSTED**)
* **Step B**: Input User: `User_A`, Amount: `500`, Location: **`Yes`**, Device: **`API`**.
* **Result**: `SUSPICIOUS` + `⚠️ SUDDEN BEHAVIORAL CHANGE DETECTED`
* **Explanation**: *"The system maintains a state for each user. When 'User_A' suddenly switches from Mobile to API from a different location, the Rule Engine overrides the AI to secure the account immediately."*

### 3. The "Pattern Match" (Supervised Learning)
* **Input**: User: `User_X`, Amount: `1500`, Location: `Yes`, Device: `Mobile`.
* **Result**: `SUSPICIOUS`
* **XAI Reasoning**: "AI detected a high match with known historical fraud patterns."

---

## 🔬 Technical "Deep Dive" for Guides
When asked about the "Black Box" problem, explain the **3-Layer Security Architecture**:

1. **Rule Engine**: Hard-coded logic for immediate threats (Location/Device swaps).
2. **Behavioral Memory**: Comparing current transaction against the user's *last* known good transaction.
3. **XAI Engine (New)**: A custom logic wrapper that translates mathematical model outputs (prob_xgb, risk_iso) into human-readable sentences.

---

## 📈 Future Sustainability
* **Biometric Authentication**: Simulating FaceID/Fingerprint for high-risk flags.
* **Graph Databases (Neo4j)**: Detecting synchronized fraud rings (Groups of accounts working together).
* **Edge Computing**: Moving the ML models to mobile devices for faster, offline detection.

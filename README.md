# 🛡️ FraudGuard AI Shield: Real-Time Fraud Detection System

**FraudGuard AI Shield** is a high-performance, intelligent security system designed to protect digital payments. It uses advanced Artificial Intelligence (AI) to monitor transactions as they happen, instantly identifying and blocking suspicious activity. Unlike standard systems, it "explains" its decisions, making it transparent and trustworthy for both banks and users.

---

## 🌟 Project Purpose & Core Vision
In today's digital world, payment fraud is evolving. Simple rules like *"don't spend more than Rs. 5000"* are no longer enough to stop modern hackers. **FraudGuard AI Shield** solves this by:
1.  **Learning Patterns**: Recognizing the "fingerprint" of known fraud tactics.
2.  **Tracking Behavior**: Individual profiling to detect when a user's habits suddenly change.
3.  **Explainable AI (XAI)**: Breaking the "Black Box" of AI by providing human-readable reasons for every flag.

---

## 🚀 Interactive Features
-   **Live Transaction Feed**: Watch payments get analyzed in real-time with a dynamic dashboard.
-   **Glassmorphism UI**: A futuristic, premium dark-mode interface designed for modern FinTech applications.
-   **Risk Heatmap**: Visual charts showing the probability of risk over time.
-   **Manual Analysis Tool**: A built-in simulator to test specific transaction scenarios (amount, location, device types).
-   **Persistent History**: Previous transactions are saved so you can review flags even after a page refresh.

---

## 🛠️ How it Works (The 3-Layer Security)
The system uses a **Hybrid AI Approach** to ensure maximum accuracy:
1.  **Supervised Learning (XGBoost)**: Trained on historical data to identify patterns used by scammers in the past.
2.  **Unsupervised Learning (Isolation Forest)**: Detects "Anomalies"—things that have never happened before but look statistically "weird."
3.  **Behavioral Memory**: Remembers your last known safe transaction. If you suddenly switch from a Mobile Phone in India to a Linux API in the USA within minutes, the AI triggers an immediate high-risk alert.

---

## 🔬 Technical Deep Dive: Under the Hood

To understand how **FraudGuard AI Shield** achieves high accuracy, let's look at the core components:

### 🌐 `app.py`: The Central Hub
Think of this file as the **"Manager"** of the entire project. It uses a tool called **Flask** to help the website talk to the AI brain. Without this, the website would just be a pretty picture with no intelligence.

-   **The Messenger (API)**: It creates special "digital doors" (called endpoints) so the website can send data to the AI and get answers back.
-   **Instant Results**: When you perform a test, this file carries the information to the AI, waits for the result, and brings it back to your screen in a split second.

#### Understanding the "Digital Doors" (Endpoints):
1.  **`/predict` (The Manual Tester)**:
    -   This door is used for the **Manual Check** section on the dashboard.
    -   When you type in a specific Amount or User ID and click "Analyze Risk," the data travels through here.
    -   The AI looks at that specific info and tells you immediately: *"This is safe"* or *"This is fraud."*

2.  **`/stream` (The Live Feed Monitor)**:
    -   This is what makes the **"Live Transaction Feed"** work on your dashboard.
    -   Every 5 seconds, the dashboard automatically "knocks on this door" to ask for updates.
    -   This file picks the latest transactions from the history, lets the AI check their risk, and sends the scrolling list back to your screen so you can monitor them live.

### 🧠 `fraud_detection.py`: The AI Brain
This is the most critical file. It contains the **Hybrid AI Intelligence** powered by two distinct Machine Learning philosophies:

#### 1. **Extreme Gradient Boosting (XGBoost)**
XGBoost is a powerful "Supervised" learning algorithm. 
-   **How it works**: It builds a series of decision trees where each new tree tries to correct the errors made by the previous ones.
-   **Role**: It excels at finding complex patterns in historical data. It knows exactly which combinations of "High Amount" + "New Device" + "Late Night" usually lead to fraud.

#### 2. **Isolation Forest**
This is an "Unsupervised" learning algorithm specifically for **Anomaly Detection**.
-   **How it works**: Instead of looking for patterns, it tries to "isolate" data points. Imagine a crowd of thousands: a person doing something completely unique is easier to point out.
-   **Role**: It identifies transactions that have never been seen before, providing protection against "Zero-Day" fraud tactics that don't exist in historical records.

#### 3. **Behavioral Memory (State Tracking)**
Unlike simple models that look at one transaction in a vacuum, our system has **Memory**.
-   **User Profiling**: It stores the last known "SAFE" state for every `user_id`.
-   **Delta Detection**: If a user typically shops on a "Mobile" in "New Delhi" and suddenly a transaction appears from a "Linux API" in "London" just 5 minutes later, the memory engine triggers a **Critical Behavioral Alert**, overriding standard scores to block the threat immediately.

### 📂 `transaction_history.csv`: The Knowledge Base
This dataset is the "Textbook" from which the AI learns. It contains thousands of rows and key features:
-   **Transaction Amount**: Helps the AI learn the "spending ceiling" for normal users.
-   **Location Change**: A binary flag indicating if the transaction is from a new geographic area.
-   **Device Type**: Categorized data (Mobile, Web, API) to detect unauthorized machine-based access.
-   **is_fraud**: The "Ground Truth" label that tells the AI which historical samples were actually malicious.

---

## 📂 Visual Source Code Map
-   `frontend/`: The **Visual Interface** built with HTML, Vanilla CSS, and JavaScript for a premium, responsive experience.
-   `generate_dataset.py`: A utility script to create synthetic, realistic banking data for custom training sessions.
-   `start_project.ps1`: A one-click automated script for Windows users to launch the entire system.

---

## 🏁 Step-by-Step Installation Guide

Follow these steps to set up the project on your local machine:

### 1. Requirements
Ensure you have **Python 3.10 or higher** installed on your system.

### 2. Install AI Libraries
Open your terminal (CMD or PowerShell) and run the following command to install the required dependencies:
```bash
pip install flask flask-cors pandas numpy scikit-learn xgboost
```

### 3. Launch the Backend Server
Navigate to the project folder in your terminal and start the AI engine:
```bash
python app.py
```
*Note: Keep this terminal window open. If you close it, the AI will stop thinking!*

### 4. Open the Dashboard
- Go into the `frontend` folder.
- Open `index.html` in any modern web browser (Google Chrome, Brave, or Safari is recommended).

### 5. Initialize the AI Intelligence
Once the dashboard is open:
- Click **"Upload History (.csv)"** on the left sidebar.
- Select the `transaction_history.csv` file from the main folder.
- Your AI is now trained and will start monitoring live activity!

---

## 👨‍💻 Project Information
- **Project Name**: FraudGuard AI Shield
- **Author**: Anant Bhadani
- **Registration No**: RA2432241010350  
- **Batch**: MCA-F  
- **Institution**: SRM Institute of Science and Technology
- **Year**: Final Year 2026

---
**Disclaimer**: This project is built for academic and demonstration purposes. For real-world banking environments, additional encryption and security layers are required.

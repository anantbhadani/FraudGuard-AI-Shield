# 🛡️ FraudGuard AI Shield

**FraudGuard AI Shield** is a smart tool that helps banks and shops stop digital thieves (fraudsters). It uses Artificial Intelligence (AI) to check every payment as it happens. If a payment looks strange, the AI flags it and explains exactly why it thinks something is wrong.

---

## 🌟 What does this project do?
In simple words, this is a security guard for online payments. It helps to:
1.  **Spot Scammers**: It knows how hackers usually steal money.
2.  **Find Strange Behavior**: It notices if a user suddenly starts doing things they never did before (like spending thousands of dollars at 3 AM from a new city).
3.  **Explain the Logic**: It doesn't just say "Stop." It says "Stop because this user is using a new device from a new country."

---

## 🚀 Easy Steps to Run the Project (For Beginners)

If you have never used code before, just follow these simple steps:

### 1. Prepare your computer
Make sure you have **Python** installed. You can download it for free from [python.org](https://www.python.org/).

### 2. Download and Setup
Open your computer's terminal (or Command Prompt) and type this to install the tools the AI needs:
```bash
pip install flask flask-cors pandas numpy scikit-learn xgboost
```

### 3. Start the "Brain" (Backend)
In your terminal, go inside the project folder and run:
```bash
python app.py
```
*Leave this window open! Your AI is now "awake" and waiting.*

### 4. Open the "Dashboard" (Frontend)
Go to the `frontend` folder and double-click the `index.html` file. It will open in your web browser (like Chrome or Edge).

### 5. Teach the AI
When you see the dashboard:
- Click the **"Upload History (.csv)"** button on the left sidebar.
- Choose the file named `transaction_history.csv` from the project folder.
- **Done!** Your AI is now trained and ready to catch fraudsters.

---

## 📚 Simple Terms You Should Know

### What is "Explainable AI"?
Imagine a judge who sends someone to jail but won't say why. That's a "Black Box." **Explainable AI** is like a judge who explains every reason for their decision so everyone can understand and trust it.

### What is a "Hybrid Model"?
We use two different AI methods together. One remembers old tricks, and the other looks for new, weird behaviors. Together, they are much stronger than one alone.

---

## ❓ Frequently Asked Questions (For Your Project Viva)

**Q1: Why is this better than old banking systems?**  
*Answer:* Old systems only follow simple rules (like "don't spend more than $100"). Our AI learns and adapts to every user's unique habits.

**Q2: Can it stop fake payments in real-time?**  
*Answer:* Yes! It checks everything in less than a second (about 20 milliseconds).

**Q3: What if I am on vacation and I spend money? Will it block me?**  
*Answer:* Not necessarily. It looks at many things, like your device and your spending history. If it's really the same device you always use, it will likely trust you.

---

## 📁 What's inside the folder?
- `app.py`: The main script that connects the AI to the website.
- `fraud_detection.py`: The actual AI "Brain" that does the thinking.
- `frontend/`: This folder contains the beautiful dashboard you see on your screen.
- `transaction_history.csv`: A list of "past data" used to teach the AI what to look for.

---
**Note:** This project is for learning. For real banks, much more complex security is added! 
**Author:** Anant Bhadani | RA2432241010350 | MCA-F | Guide: Dr. R. Shanthi

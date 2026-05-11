# 🚀 Quick Start Guide - ResAI

## Get Started in 3 Steps!

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start the Server
```bash
python run.py
```

You should see:
```
* Running on http://127.0.0.1:5000
* Debug mode: on
```

### Step 3: Open Your Browser
Navigate to: **http://localhost:5000**

---

## 🎯 Try These Features

### 1️⃣ Text Analyzer (Bias Detection)
1. Click **"Text Analyzer"** in the navbar
2. Try a quick example: Click **"Gender Bias Example"**
3. Click **"🔍 Analyze"**
4. See results:
   - Bias score: 80%
   - Risk level: Medium
   - Highlighted problematic words
   - Bias-free rewritten version
   - Recommendations

### 2️⃣ Email Scanner (Spam/Phishing Detection) ⭐ NEW
1. Click **"Email Scanner"** in the navbar
2. Try a quick example: Click **"Spam Example"**
3. Click **"🔍 Scan Email"**
4. See results:
   - Safety level: Suspicious/Dangerous
   - Spam score: 90%
   - Phishing threats detected
   - Misinformation flags
   - Safety recommendations

### 3️⃣ Create an Account (Optional)
1. Click **"Login"** in the navbar
2. Switch to **"Register"** tab
3. Enter:
   - Username: `testuser`
   - Email: `test@example.com`
   - Password: `password123`
4. Click **"Create Account"**
5. You're now logged in!

### 4️⃣ View Dashboard
1. Click **"Dashboard"** (requires login)
2. See your statistics:
   - Total analyses
   - Average bias/toxicity scores
   - Risk distribution charts
   - Recent history

---

## 📧 Test Email Scanner Examples

### Example 1: Spam Email
```
Subject: URGENT: You've Won $1,000,000!!!
Body: Congratulations! Click here NOW to claim your prize!
```
**Expected Result:** High spam score, Suspicious safety level

### Example 2: Phishing Email
```
Subject: Security Alert: Unusual Activity
Body: Your account will be suspended unless you verify immediately.
Click: http://paypal-verify.suspicious.com
```
**Expected Result:** High phishing score, Dangerous safety level

### Example 3: Fake News
```
Subject: SHOCKING: Doctors Don't Want You To Know!
Body: UNBELIEVABLE discovery! Wake up sheeple!
```
**Expected Result:** High misinformation score, Low credibility

---

## 🔍 Test Text Analyzer Examples

### Example 1: Gender Bias
```
Women cannot handle management roles.
```
**Expected Result:** 80% gender bias, Medium risk

### Example 2: Age Bias
```
Old people can't learn new technology.
```
**Expected Result:** 80% age bias, Medium risk

### Example 3: Socioeconomic Bias
```
Poor people are lazy and stupid.
```
**Expected Result:** 100% socioeconomic bias, High risk

---

## 🎨 Features to Explore

✅ **Dark/Light Theme** - Click the theme toggle button
✅ **PDF Export** - Export analysis results as PDF
✅ **Analysis History** - View all past scans (requires login)
✅ **Flag Content** - Report problematic content
✅ **Admin Panel** - Create admin user to access (see below)

---

## 👑 Create Admin User

1. Register a normal account first
2. Stop the server (Ctrl+C)
3. Open Python shell:
```bash
python
```
4. Run:
```python
from backend.app import create_app
from backend.models.db_models import db, User

app = create_app()
with app.app_context():
    user = User.query.filter_by(email='test@example.com').first()
    user.is_admin = True
    db.session.commit()
    print("Admin user created!")
```
5. Restart server: `python run.py`
6. Login and access **Admin Panel**

---

## 🐛 Troubleshooting

### Issue: "Module not found"
**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "Port already in use"
**Solution:** Kill the process or change port in `run.py`
```python
app.run(debug=True, port=5001)  # Change to 5001
```

### Issue: "Database error"
**Solution:** Delete database and restart
```bash
del resai.db  # Windows
rm resai.db   # Linux/Mac
python run.py
```

### Issue: "NLTK data not found"
**Solution:** Download NLTK data
```python
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet'); nltk.download('punkt_tab')"
```

---

## 📱 Access from Other Devices

To access from phone/tablet on same network:

1. Find your computer's IP address:
   - Windows: `ipconfig` (look for IPv4)
   - Mac/Linux: `ifconfig` (look for inet)

2. Start server with:
```python
# In run.py, change to:
app.run(debug=True, host='0.0.0.0', port=5000)
```

3. On other device, visit:
```
http://YOUR_IP_ADDRESS:5000
```

---

## 🎓 Learning Resources

### Understanding the Code
- `backend/services/analyzer.py` - Text bias detection logic
- `backend/services/email_analyzer.py` - Email spam/phishing detection
- `frontend/html/analyze.html` - Text analyzer UI
- `frontend/html/email.html` - Email scanner UI

### Key Concepts
- **Bias Detection**: Pattern matching + keyword analysis
- **Spam Detection**: Urgency indicators + suspicious phrases
- **Phishing Detection**: Malicious links + fake urgency
- **Risk Scoring**: Weighted combination of all factors

---

## 🚀 Next Steps

1. ✅ Test all features
2. ✅ Try different examples
3. ✅ Create an account
4. ✅ View your dashboard
5. ✅ Export a PDF report
6. ✅ Explore the admin panel
7. ✅ Read the documentation files

---

## 📚 Documentation Files

- `README.md` - Main documentation
- `IMPROVEMENTS.md` - Text analyzer improvements
- `EMAIL_SCANNER_DOCS.md` - Email scanner guide
- `FEATURE_SUMMARY.md` - Complete feature list
- `QUICK_START.md` - This file

---

## 💡 Tips

- Use **quick examples** to test features instantly
- **Login** to save your analysis history
- Try **different email types** (General/Marketing/Personal)
- Check the **recommendations** for actionable advice
- Export **PDF reports** for documentation
- Use **dark mode** for comfortable viewing

---

## ✨ Enjoy ResAI!

You now have a complete AI-powered platform for:
- ✅ Detecting bias in text
- ✅ Identifying toxic content
- ✅ Scanning emails for spam
- ✅ Spotting phishing attempts
- ✅ Detecting fake news
- ✅ Ensuring ethical AI usage

**Happy analyzing! 🎉**

# ResAI – AI-Powered Ethical Content, Bias, Spam & Fake Email Detection System

A comprehensive full-stack web application that detects bias, toxicity, ethical risks, spam, phishing, and misinformation in AI-generated text and emails.

## Features

### Text Analysis
- 8 types of bias detection (gender, racial, religious, cultural, political, age, socioeconomic, language)
- Toxicity & hate speech analysis
- Ethical risk scoring (Low / Medium / High)
- Bias-free text rewriting
- Explainable AI with word highlighting
- Actionable recommendations

### Email & Spam Detection
- **Spam Detection**: Identifies promotional spam, scams, and unwanted emails
- **Phishing Detection**: Detects credential theft, fake urgency, and malicious links
- **Fake News Detection**: Spots misinformation, sensational claims, and unverified sources
- **Email Safety Scoring**: Overall risk assessment (Safe / Suspicious / Dangerous)
- **Real-time Analysis**: Instant scanning of email content

### Additional Features
- PDF report export
- Analytics dashboard with charts
- Admin panel for content moderation
- JWT authentication
- Analysis history tracking

## Tech Stack
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Backend**: Python, Flask, SQLAlchemy
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **NLP**: NLTK, regex-based pattern matching
- **Auth**: JWT (flask-jwt-extended)

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure environment
Edit `.env` with your secret keys (defaults work for development).

### 3. Run the server
```bash
python run.py
```

### 4. Open the app
Open `frontend/html/index.html` in your browser, or navigate to `http://localhost:5000`.

## Project Structure
```
resai/
├── frontend/
│   ├── css/style.css
│   ├── js/app.js, navbar.js
│   └── html/index.html, login.html, analyze.html, email.html,
│         dashboard.html, reports.html, admin.html, about.html
├── backend/
│   ├── app.py              # Flask app factory
│   ├── models/db_models.py # SQLAlchemy models
│   ├── routes/             # auth, analysis, email, admin blueprints
│   └── services/           # analyzer.py, email_analyzer.py, report_generator.py
├── run.py
├── requirements.txt
└── .env
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register user |
| POST | `/api/auth/login` | Login |
| GET | `/api/auth/me` | Current user |
| POST | `/api/analyze` | Analyze text for bias |
| POST | `/api/email/analyze-email` | Analyze email for spam/phishing |
| GET | `/api/email/email-stats` | Email analysis statistics |
| GET | `/api/history` | Analysis history |
| GET | `/api/stats` | User statistics |
| GET | `/api/report/<id>/pdf` | Export PDF |
| POST | `/api/flag` | Flag content |
| GET | `/api/admin/overview` | Admin stats |
| GET | `/api/admin/reports` | All reports |
| GET | `/api/admin/users` | All users |

## Creating an Admin User
After registering, update the database directly:
```sql
UPDATE users SET is_admin = 1 WHERE email = 'your@email.com';
```

## Deployment
- **Backend**: Deploy to Render/Railway with `gunicorn run:app`
- **Frontend**: Deploy to Vercel/Netlify (static files)
- **Database**: Switch `DATABASE_URL` to PostgreSQL/MongoDB Atlas

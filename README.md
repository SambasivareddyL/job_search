# 🤖 Walmart Job Bot — Setup Guide
### Built for: Sambasiva Reddy Lakkireddy | Bentonville, AR

---

## ✅ What This Bot Does
1. Searches Walmart Careers + LinkedIn for Data Engineer roles near Bentonville, AR
2. Scores each job against your resume using AI (free Gemini API)
3. Tailors your resume for each strong match
4. Generates a personalized cover letter
5. Opens the job application page in your browser
6. You click Apply — it tracks it in a local database

---

## 🚀 Setup (One Time)

### Step 1: Install Python
Download from https://python.org (version 3.9+)

### Step 2: Install dependencies
```bash
pip install -r requirements.txt
playwright install chromium
```

### Step 3: Get Free Gemini API Key
1. Go to https://aistudio.google.com
2. Sign in with your Google account
3. Click "Get API Key" → "Create API Key"
4. Copy the key

### Step 4: Add your Gemini API key
Open `config.py` and replace:
```python
GEMINI_API_KEY = "paste-your-gemini-key-here"
```
with your actual key.

---

## ▶️ Run the Bot

```bash
cd jobs_apps
source .venv/bin/activate
python main.py
```

The bot will:
- Run immediately when started
- Then run automatically every day at 9:00 AM

---

## 📊 Check Your Applications Anytime

```bash
python -c "from tracker import print_summary; print_summary()"
```

---

## 📁 File Structure

```
walmart-job-bot/
├── main.py               # ← Run this!
├── config.py             # Your profile & API key
├── walmart_scraper.py    # Fetches Walmart Careers jobs
├── linkedin_scraper.py   # Fetches LinkedIn Walmart jobs
├── resume_tailor.py      # AI resume tailoring (Gemini)
├── tracker.py            # SQLite job tracking
├── requirements.txt      # Python dependencies
├── jobs.db               # Auto-created: your job history
└── resumes/              # Auto-created: tailored resumes
    ├── resume_walmart-123.txt
    ├── cover_walmart-123.txt
    └── ...
```

---

## ⚙️ Customize

In `config.py` you can adjust:
- `min_match_score` — raise to 75+ for stricter filtering
- `job_titles` — add/remove job titles to search
- `keywords` — add more tech skills to match on
- `search_location` — change city/state

---

## 💰 Cost
- Gemini API: **$0** (free tier: 1,500 requests/day)
- Everything else: **$0**
- **Total: Free!**

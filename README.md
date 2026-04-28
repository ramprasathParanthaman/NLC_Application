# 🚨 NLC India Job Alert Bot

Automatically checks NLC India's careers page **3 times a day** and sends you a **WhatsApp message** if a matching job is found.

| Role | Alert Goes To |
|------|--------------|
| 🖥️ Data Engineer | Your WhatsApp |
| 🌿 Environmental Engineer | Family member's WhatsApp |

---

## 📁 Files

```
nlc-job-alert/
├── nlc_job_alert.py              ← Main scraper + alert script
├── requirements.txt              ← Python dependencies
├── .github/
│   └── workflows/
│       └── nlc_alert.yml         ← GitHub Actions scheduler
└── README.md
```

---

## ⚙️ Setup Guide (One-Time, ~15 minutes)

### Step 1 — Create a GitHub Repository

1. Go to [github.com](https://github.com) → **New repository**
2. Name it: `nlc-job-alert`
3. Make it **Private** ✅
4. Upload all these files into it

---

### Step 2 — Set Up Twilio WhatsApp Sandbox (Free)

1. Sign up at [twilio.com](https://www.twilio.com) (free account)
2. Go to **Messaging → Try it out → Send a WhatsApp message**
3. You'll see a sandbox number like `+14155238886`
4. **Join the sandbox:**
   - From YOUR WhatsApp, send: `join <your-sandbox-word>` to `+14155238886`
   - From FAMILY member's WhatsApp, send the same join message
5. Note down:
   - **Account SID** (from Twilio dashboard)
   - **Auth Token** (from Twilio dashboard)
   - **From number**: `whatsapp:+14155238886` (the sandbox number)

---

### Step 3 — Add GitHub Secrets

In your GitHub repo → **Settings → Secrets and variables → Actions → New repository secret**

Add these 5 secrets:

| Secret Name | Value |
|-------------|-------|
| `TWILIO_ACCOUNT_SID` | Your Twilio Account SID |
| `TWILIO_AUTH_TOKEN` | Your Twilio Auth Token |
| `TWILIO_WHATSAPP_FROM` | `whatsapp:+14155238886` |
| `ALERT_TO_RAMPRASATH` | `whatsapp:+91XXXXXXXXXX` ← Your number |
| `ALERT_TO_FAMILY` | `whatsapp:+91XXXXXXXXXX` ← Family member's number |

> ⚠️ Format numbers as: `whatsapp:+91XXXXXXXXXX` (with country code, no spaces)

---

### Step 4 — Enable GitHub Actions

1. Go to your repo → **Actions** tab
2. If prompted, click **"I understand my workflows, go ahead and enable them"**
3. You'll see `NLC India Job Alert` workflow listed

---

### Step 5 — Test It Manually

1. Go to **Actions → NLC India Job Alert → Run workflow**
2. Click the green **Run workflow** button
3. Watch the logs — you should see it scraping NLC India's site
4. If a match is found → WhatsApp message arrives! 🎉

---

## 🕐 Schedule

The bot runs automatically at these times (IST):

| Run | IST Time |
|-----|----------|
| Morning | 8:00 AM |
| Afternoon | 1:00 PM |
| Evening | 7:00 PM |

---

## 📱 Sample WhatsApp Message

```
🚨 NLC India Job Alert 🚨
Role: 🖥️ Data Engineer
Found: 1 opening(s)
Checked at: 15 May 2025, 08:00 AM

─────────────────────
1. Recruitment for Data Engineer Posts - 2025
   🔗 https://www.nlcindia.in/...

─────────────────────
Apply quickly! 💼
NLC Careers: https://www.nlcindia.in/new_website/career/career.htm
```

---

## 🔧 Customization

### Add more keywords
Edit `ROLES` dict in `nlc_job_alert.py`:
```python
"Data Engineer": {
    "keywords": ["data engineer", "big data", "spark engineer", "azure data"],
    ...
}
```

### Change check times
Edit the cron lines in `.github/workflows/nlc_alert.yml`:
```yaml
- cron: "30 2 * * *"   # 8:00 AM IST
```
Use [crontab.guru](https://crontab.guru) to adjust.

---

## ❓ Troubleshooting

| Problem | Fix |
|---------|-----|
| No WhatsApp received | Make sure you joined the Twilio sandbox first |
| Workflow not running | Check Actions tab is enabled in repo settings |
| Script errors | Check Actions logs for details |
| Getting duplicate alerts | The `seen_jobs.json` cache handles this — ignore first run duplicates |

---

## 📝 Notes

- The Twilio **free sandbox** requires both numbers to join the sandbox first. This is only for testing. For permanent production use, you'd need a paid Twilio number.
- NLC India's website structure may change — if alerts stop working, re-run manually and check the logs.
- The cache (`seen_jobs.json`) is stored between runs using GitHub Actions cache, so you won't get duplicate alerts.

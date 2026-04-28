"""
NLC India Job Alert Bot
Scrapes NLC India careers page for job openings and sends WhatsApp alerts via Twilio.
Checks for: Environmental Engineer & Data Engineer roles
"""

import os
import json
import hashlib
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from twilio.rest import Client

# ─── CONFIG ───────────────────────────────────────────────────────────────────
# These are loaded from GitHub Secrets (environment variables)
TWILIO_ACCOUNT_SID = os.environ["TWILIO_ACCOUNT_SID"]
TWILIO_AUTH_TOKEN  = os.environ["TWILIO_AUTH_TOKEN"]
TWILIO_FROM        = os.environ["TWILIO_WHATSAPP_FROM"]   # e.g. whatsapp:+14155238886
ALERT_TO_1         = os.environ["ALERT_TO_RAMPRASATH"]    # Your number  (Data Engineer alerts)
ALERT_TO_2         = os.environ["ALERT_TO_FAMILY"]        # Family number (Environmental Engineer alerts)

# NLC India careers URLs to scrape
NLC_CAREERS_URLS = [
    "https://www.nlcindia.in/new_website/career/career.htm",
    "https://www.nlcindia.in/new_website/career/current_openings.htm",
    "https://www.nlcindia.in/new_website/Recruitment/Recruitment.htm",
]

# Keywords to search for each role
ROLES = {
    "Data Engineer": {
        "keywords": ["data engineer", "data engineering", "big data", "data analyst engineer", "etl engineer"],
        "whatsapp_to": ALERT_TO_1,
        "label": "🖥️ Data Engineer"
    },
    "Environmental Engineer": {
        "keywords": ["environmental engineer", "environment engineer", "environmental", "env engineer"],
        "whatsapp_to": ALERT_TO_2,
        "label": "🌿 Environmental Engineer"
    },
}

# Cache file to avoid re-sending the same alerts
CACHE_FILE = "seen_jobs.json"

# ─── HELPERS ──────────────────────────────────────────────────────────────────

def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            return json.load(f)
    return {}

def save_cache(cache):
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, indent=2)

def make_job_id(text, url):
    """Create a unique ID for a job posting to detect duplicates."""
    raw = f"{text.strip().lower()}{url}"
    return hashlib.md5(raw.encode()).hexdigest()

def fetch_page(url):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }
    try:
        resp = requests.get(url, headers=headers, timeout=20)
        resp.raise_for_status()
        return resp.text
    except Exception as e:
        print(f"[WARN] Could not fetch {url}: {e}")
        return None

def extract_job_links(html, base_url, role_keywords):
    """
    Parse page HTML and find all links/text matching role keywords.
    Returns list of dicts: {title, link, source_url}
    """
    soup = BeautifulSoup(html, "html.parser")
    found = []

    # Check all <a> tags
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        href = a["href"]

        # Make absolute URL
        if href.startswith("http"):
            full_url = href
        elif href.startswith("/"):
            from urllib.parse import urlparse
            parsed = urlparse(base_url)
            full_url = f"{parsed.scheme}://{parsed.netloc}{href}"
        else:
            full_url = base_url.rsplit("/", 1)[0] + "/" + href

        combined = (text + " " + href).lower()
        for kw in role_keywords:
            if kw.lower() in combined:
                found.append({
                    "title": text if text else href,
                    "link": full_url,
                    "source_url": base_url
                })
                break

    # Also check plain text blocks (tables, paragraphs)
    for tag in soup.find_all(["td", "p", "li", "div"]):
        text = tag.get_text(strip=True)
        for kw in role_keywords:
            if kw.lower() in text.lower() and len(text) > 5:
                found.append({
                    "title": text[:200],
                    "link": base_url,
                    "source_url": base_url
                })
                break

    return found

def send_whatsapp(to_number, message):
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    msg = client.messages.create(
        from_=TWILIO_FROM,
        to=to_number,
        body=message
    )
    print(f"[OK] WhatsApp sent to {to_number} | SID: {msg.sid}")

def build_message(role_label, jobs):
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    lines = [
        f"🚨 *NLC India Job Alert* 🚨",
        f"Role: {role_label}",
        f"Found: {len(jobs)} opening(s)",
        f"Checked at: {now}",
        "",
        "─────────────────────",
    ]
    for i, job in enumerate(jobs[:5], 1):  # Cap at 5 per message
        lines.append(f"{i}. {job['title'][:100]}")
        lines.append(f"   🔗 {job['link']}")
        lines.append("")

    lines.append("─────────────────────")
    lines.append("Apply quickly! 💼")
    lines.append("NLC Careers: https://www.nlcindia.in/new_website/career/career.htm")
    return "\n".join(lines)

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    print(f"\n{'='*50}")
    print(f"NLC Job Alert Run — {datetime.now().strftime('%d %b %Y %I:%M %p')}")
    print(f"{'='*50}")

    cache = load_cache()
    new_findings = {role: [] for role in ROLES}

    for url in NLC_CAREERS_URLS:
        print(f"\n[FETCH] {url}")
        html = fetch_page(url)
        if not html:
            continue

        for role_name, config in ROLES.items():
            jobs = extract_job_links(html, url, config["keywords"])
            print(f"  [{role_name}] Raw matches: {len(jobs)}")

            for job in jobs:
                job_id = make_job_id(job["title"], job["link"])
                if job_id not in cache:
                    cache[job_id] = {
                        "role": role_name,
                        "title": job["title"],
                        "link": job["link"],
                        "found_at": datetime.now().isoformat()
                    }
                    new_findings[role_name].append(job)
                    print(f"  [NEW] {job['title'][:80]}")
                else:
                    print(f"  [SEEN] {job['title'][:80]}")

    # Send alerts for new findings
    alerts_sent = 0
    for role_name, config in ROLES.items():
        jobs = new_findings[role_name]
        if jobs:
            print(f"\n[ALERT] Sending WhatsApp for {role_name} ({len(jobs)} new)...")
            msg = build_message(config["label"], jobs)
            send_whatsapp(config["whatsapp_to"], msg)
            alerts_sent += 1
        else:
            print(f"\n[SKIP] No new openings for {role_name}")

    save_cache(cache)

    print(f"\n{'='*50}")
    print(f"Done. Alerts sent: {alerts_sent}")
    print(f"Total cached jobs: {len(cache)}")
    print(f"{'='*50}\n")

if __name__ == "__main__":
    main()

import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load the webhook URL
load_dotenv()
webhook_url = os.environ.get("MAKE_WEBHOOK_URL")

if not webhook_url:
    print("❌ ERROR: MAKE_WEBHOOK_URL is missing from your .env file!")
    exit()

# 1. The exact data
job_title = "Software Developer - Full Stack"
company_name = "ASD Cybersecurity"
study_plan = "Phase 1: Backend Foundations (Node.js & Express)"
study_date = "2026-06-18"
study_time = "11:00"

# 2. Create the naive datetime
start_datetime_str = f"{study_date}T{study_time}:00"
start_dt = datetime.strptime(start_datetime_str, "%Y-%m-%dT%H:%M:%S")
end_dt = start_dt + timedelta(hours=2)

# 3. THE FIX: Attach the IST Timezone offset (+05:30) directly to the string!
timezone_offset = "+05:30" 
start_iso_tz = start_dt.isoformat() + timezone_offset
end_iso_tz = end_dt.isoformat() + timezone_offset

# 4. The Payload
payload = {
    "job_title": job_title,
    "company_name": company_name,
    "study_plan": study_plan,
    "start_iso": start_iso_tz,  # This will look like: 2026-06-18T11:00:00+05:30
    "end_iso": end_iso_tz       # This will look like: 2026-06-18T13:00:00+05:30
}

print(f"🚀 Firing payload to Make.com...")
print(f"Data: {payload}")

try:
    response = requests.post(webhook_url, json=payload)
    response.raise_for_status()
    print(f"✅ SUCCESS! Status Code: {response.status_code}")
    print(f"📅 Check your Google Calendar for {study_date} at {study_time}!")
except Exception as e:
    print(f"❌ FAILED: {e}")
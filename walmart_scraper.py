# walmart_scraper.py — Fetch Walmart job listings from Careers portal

import requests
from config import MY_PROFILE

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json"
}

def fetch_walmart_jobs():
    jobs = []
    print("🔍 Fetching Walmart Careers jobs...")

    for title in MY_PROFILE["job_titles"]:
        try:
            url = "https://careers.walmart.com/api/jobs"
            params = {
                "q": title,
                "location": MY_PROFILE["search_location"],
                "start": 0,
                "num": 10,
                "sort": "date"
            }
            response = requests.get(url, params=params, headers=HEADERS, timeout=10)

            if response.status_code == 200:
                try:
                    data = response.json()
                except ValueError:
                    print(f"   ⚠️  Walmart API returned invalid JSON for '{title}'")
                    continue

                postings = data.get("jobPostings") or data.get("results") or data.get("jobs") or []
                if not isinstance(postings, list):
                    postings = []
                print(f"   Found {len(postings)} jobs for '{title}'")

                for job in postings:
                    job_id = str(job.get("jobId") or job.get("id") or "")
                    if not job_id:
                        fallback = f"{title}-{job.get('title', '')}-{job.get('location', '')}"
                        job_id = str(abs(hash(fallback)))
                    jobs.append({
                        "id": f"walmart-{job_id}",
                        "title": job.get("title", "Unknown"),
                        "company": "Walmart",
                        "location": job.get("location", MY_PROFILE["search_location"]),
                        "url": f"https://careers.walmart.com/jobs/{job_id}",
                        "description": job.get("description", job.get("title", ""))
                    })
            else:
                print(f"   ⚠️  Walmart API returned {response.status_code} for '{title}'")

        except Exception as e:
            print(f"   ❌ Error fetching Walmart jobs for '{title}': {e}")

    # Deduplicate by job id
    seen = set()
    unique_jobs = []
    for job in jobs:
        if job["id"] not in seen:
            seen.add(job["id"])
            unique_jobs.append(job)

    print(f"✅ Total unique Walmart jobs found: {len(unique_jobs)}")
    return unique_jobs

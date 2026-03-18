# linkedin_scraper.py — Fetch Walmart job listings from LinkedIn (no login needed)

import requests
from bs4 import BeautifulSoup
from urllib.parse import quote
from config import MY_PROFILE

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

WALMART_LINKEDIN_COMPANY_ID = "2190"  # Walmart's official LinkedIn company ID

def fetch_linkedin_jobs():
    jobs = []
    print("🔍 Fetching LinkedIn Walmart jobs...")

    for title in MY_PROFILE["job_titles"][:4]:  # Limit to avoid rate limiting
        try:
            query = quote(title)
            location = quote(MY_PROFILE["search_location"])

            url = (
                f"https://www.linkedin.com/jobs/search/"
                f"?keywords={query}"
                f"&location={location}"
                f"&f_C={WALMART_LINKEDIN_COMPANY_ID}"
                f"&sortBy=DD"
                f"&distance=50"
            )

            response = requests.get(url, headers=HEADERS, timeout=10)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")
                cards = soup.select("div.job-search-card, div.base-card")

                print(f"   Found {len(cards)} LinkedIn jobs for '{title}'")

                for card in cards[:10]:
                    try:
                        title_el = card.select_one("h3.base-search-card__title")
                        company_el = card.select_one("h4.base-search-card__subtitle")
                        location_el = card.select_one("span.job-search-card__location")
                        link_el = card.select_one("a.base-card__full-link")

                        if not title_el or not link_el:
                            continue

                        href = link_el.get("href", "")
                        cleaned_href = href.split("?")[0].rstrip("/")
                        job_id = ""
                        if "-" in cleaned_href:
                            candidate_id = cleaned_href.split("-")[-1]
                            if candidate_id.isdigit():
                                job_id = candidate_id

                        if not job_id:
                            fallback = f"{title_el.text.strip()}-{company_el.text.strip() if company_el else 'Walmart'}-{location_el.text.strip() if location_el else 'unknown'}"
                            job_id = str(abs(hash(fallback)))

                        jobs.append({
                            "id": f"linkedin-{job_id}",
                            "title": title_el.text.strip(),
                            "company": company_el.text.strip() if company_el else "Walmart",
                            "location": location_el.text.strip() if location_el else "",
                            "url": href.split("?")[0],
                            "description": title_el.text.strip()
                        })
                    except Exception:
                        continue
            else:
                print(f"   ⚠️  LinkedIn returned {response.status_code} for '{title}'")

        except Exception as e:
            print(f"   ❌ Error fetching LinkedIn jobs for '{title}': {e}")

    # Deduplicate
    seen = set()
    unique_jobs = []
    for job in jobs:
        if job["id"] not in seen:
            seen.add(job["id"])
            unique_jobs.append(job)

    print(f"✅ Total unique LinkedIn jobs found: {len(unique_jobs)}")
    return unique_jobs

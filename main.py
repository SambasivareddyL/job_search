# main.py — Daily Job Bot Runner
# Run this file every day to find and prep Walmart job applications

import os
import webbrowser
import schedule
import time
from walmart_scraper import fetch_walmart_jobs
from linkedin_scraper import fetch_linkedin_jobs
from resume_tailor import score_job, tailor_resume, generate_cover_letter, save_resume_to_file
from tracker import init_db, is_seen, save_job, mark_applied, mark_skipped, print_summary
from config import MY_PROFILE

def run_bot():
    print("\n" + "="*60)
    print("🤖  WALMART JOB BOT STARTING")
    print("="*60)

    # Setup
    init_db()
    os.makedirs("resumes", exist_ok=True)

    # Step 1: Fetch jobs from both sources
    walmart_jobs = fetch_walmart_jobs()
    linkedin_jobs = fetch_linkedin_jobs()
    all_jobs = walmart_jobs + linkedin_jobs

    print(f"\n📋 Total jobs found: {len(all_jobs)}")
    print(f"   Walmart: {len(walmart_jobs)} | LinkedIn: {len(linkedin_jobs)}\n")

    new_jobs = [j for j in all_jobs if not is_seen(j["id"])]
    print(f"🆕 New (unseen) jobs: {len(new_jobs)}\n")

    if not new_jobs:
        print("✅ No new jobs today. Check back tomorrow!\n")
        print_summary()
        return

    # Step 2: Score and process each new job
    good_matches = []
    for job in new_jobs:
        print(f"📊 Scoring: {job['title']} at {job['company']} ({job['location']})")
        score = score_job(job["title"], job["description"])
        job["score"] = score
        print(f"   Match Score: {score}% ", end="")

        if score >= MY_PROFILE["min_match_score"]:
            print("✅ Good match!")
            good_matches.append(job)
        else:
            print("⏭️  Below threshold, skipping.")
            save_job(job)
            mark_skipped(job["id"])

    print(f"\n🎯 Good matches (score ≥ {MY_PROFILE['min_match_score']}%): {len(good_matches)}\n")

    if not good_matches:
        print("No strong matches found today.\n")
        print_summary()
        return

    # Step 3: For each good match, tailor resume and open browser
    for i, job in enumerate(good_matches, 1):
        print(f"\n{'─'*60}")
        print(f"[{i}/{len(good_matches)}] {job['title']}")
        print(f"    Company  : {job['company']}")
        print(f"    Location : {job['location']}")
        print(f"    Match    : {job['score']}%")
        print(f"    URL      : {job['url']}")

        print(f"\n   ✍️  Tailoring resume...")
        tailored = tailor_resume(job["title"], job["description"])
        resume_file = save_resume_to_file(tailored, job["id"].replace("-", "_"))
        print(f"   💾 Resume saved: {resume_file}")

        print(f"\n   📝 Generating cover letter...")
        cover = generate_cover_letter(job["title"], job["company"], job["description"])
        cover_file = f"resumes/cover_{job['id'].replace('-', '_')}.txt"
        with open(cover_file, "w") as f:
            f.write(cover)
        print(f"   💾 Cover letter saved: {cover_file}")

        # Save job to DB
        save_job(job)

        # Show a preview of the tailored resume
        print(f"\n   📄 Resume Preview (first 300 chars):")
        print(f"   {tailored[:300]}...")

        # Open the application page in browser
        print(f"\n   🌐 Opening application page in your browser...")
        webbrowser.open(job["url"])

        # Wait for user to apply
        print(f"\n   ⏳ Please apply on the opened page.")
        print(f"      Your tailored resume is at: {resume_file}")
        print(f"      Your cover letter is at:    {cover_file}")
        response = input(f"\n   Did you apply? (y/n/skip): ").strip().lower()

        if response == "y":
            mark_applied(job["id"], resume_file)
            print(f"   ✅ Marked as APPLIED!")
        elif response == "skip":
            print(f"   ⏭️  Skipped.")
        else:
            mark_skipped(job["id"])
            print(f"   ❌ Marked as skipped.")

    # Step 4: Show final summary
    print(f"\n{'='*60}")
    print("📊 SESSION SUMMARY")
    print_summary()
    print("✅ Bot session complete!\n")

def main():
    print("🚀 Walmart Job Bot")
    print("   Running now, then every day at 9:00 AM\n")

    # Run immediately on start
    run_bot()

    # Then schedule daily at 9am
    schedule.every().day.at("09:00").do(run_bot)

    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    main()

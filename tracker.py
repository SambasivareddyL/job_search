# tracker.py — SQLite database to track all jobs found and applied

import sqlite3
from datetime import datetime

DB_FILE = "jobs.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id          TEXT PRIMARY KEY,
            title       TEXT,
            company     TEXT,
            location    TEXT,
            url         TEXT,
            score       INTEGER,
            status      TEXT DEFAULT 'pending',
            resume_file TEXT,
            date_found  TEXT,
            date_applied TEXT
        )
    """)
    conn.commit()
    conn.close()
    print("✅ Database initialized.")

def is_seen(job_id):
    conn = sqlite3.connect(DB_FILE)
    row = conn.execute("SELECT id FROM jobs WHERE id=?", (job_id,)).fetchone()
    conn.close()
    return row is not None

def save_job(job):
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        INSERT OR IGNORE INTO jobs (id, title, company, location, url, score, date_found)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        job["id"], job["title"], job["company"],
        job["location"], job["url"], job.get("score", 0),
        datetime.now().strftime("%Y-%m-%d %H:%M")
    ))
    conn.commit()
    conn.close()

def mark_applied(job_id, resume_file=""):
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        UPDATE jobs SET status='applied', date_applied=?, resume_file=?
        WHERE id=?
    """, (datetime.now().strftime("%Y-%m-%d %H:%M"), resume_file, job_id))
    conn.commit()
    conn.close()

def mark_skipped(job_id):
    conn = sqlite3.connect(DB_FILE)
    conn.execute("UPDATE jobs SET status='skipped' WHERE id=?", (job_id,))
    conn.commit()
    conn.close()

def print_summary():
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute("""
        SELECT title, company, location, score, status, date_found, date_applied
        FROM jobs ORDER BY date_found DESC LIMIT 50
    """).fetchall()
    conn.close()

    print("\n" + "="*80)
    print(f"{'TITLE':<35} {'COMPANY':<15} {'SCORE':<7} {'STATUS':<10} {'DATE'}")
    print("="*80)
    for r in rows:
        title, company, location, score, status, date_found, date_applied = r
        date = date_applied if status == "applied" else date_found
        print(f"{title[:34]:<35} {company[:14]:<15} {score:<7} {status:<10} {date or ''}")
    print("="*80 + "\n")

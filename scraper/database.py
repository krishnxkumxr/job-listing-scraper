"""SQLite persistence for scraped job listings."""

import sqlite3
from pathlib import Path
from typing import Any, Iterable


CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_title TEXT NOT NULL,
    company_name TEXT,
    location TEXT,
    description TEXT,
    application_url TEXT NOT NULL UNIQUE,
    source_url TEXT NOT NULL,
    posted_date TEXT,
    scraped_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


def save_jobs(jobs: Iterable[dict[str, Any]], database_path: str | Path) -> int:
    """Insert new jobs and ignore duplicate application URLs; return inserts."""
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = [
        (
            job.get("job_title"),
            job.get("company_name"),
            job.get("location"),
            job.get("description"),
            job.get("application_url"),
            job.get("source_url"),
            job.get("posted_date"),
        )
        for job in jobs
    ]

    with sqlite3.connect(path) as connection:
        connection.execute(CREATE_TABLE_SQL)
        before = connection.total_changes
        connection.executemany(
            """INSERT OR IGNORE INTO jobs
               (job_title, company_name, location, description, application_url,
                source_url, posted_date)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            rows,
        )
        return connection.total_changes - before


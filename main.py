"""Command-line entry point for the Job Listing Scraper."""

import argparse
import json
import logging
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

from config import CSV_PATH, DATABASE_PATH, JSON_PATH, OUTPUT_DIR, REQUEST_DELAY, REQUEST_TIMEOUT
from scraper import scrape_jobs
from scraper.database import save_jobs


LOGGER = logging.getLogger("job_listing_scraper")
FIELDS = [
    "job_title",
    "company_name",
    "location",
    "description",
    "application_url",
    "source_url",
    "posted_date",
]


def write_outputs(jobs: list[dict[str, Any]], output_dir: Path = OUTPUT_DIR) -> tuple[Path, Path]:
    """Write job records to UTF-8 CSV and JSON files."""
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / CSV_PATH.name
    json_path = output_dir / JSON_PATH.name
    frame = pd.DataFrame(jobs, columns=FIELDS)
    frame.to_csv(csv_path, index=False, encoding="utf-8")
    with json_path.open("w", encoding="utf-8") as json_file:
        json.dump(jobs, json_file, ensure_ascii=False, indent=2)
        json_file.write("\n")
    return csv_path, json_path


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Scrape the public Real Python Fake Jobs practice site."
    )
    parser.add_argument("--max-pages", type=int, help="Limit listing pages (default: follow all pages).")
    parser.add_argument("--delay", type=float, default=REQUEST_DELAY, help="Seconds between requests (default: 0.25).")
    parser.add_argument("--timeout", type=int, default=REQUEST_TIMEOUT, help="Request timeout in seconds (default: 15).")
    parser.add_argument("--skip-descriptions", action="store_true", help="Do not request individual job detail pages.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR, help="Directory for CSV, JSON, and SQLite output.")
    parser.add_argument("--database", type=Path, help="Optional SQLite file path.")
    parser.add_argument("--verbose", action="store_true", help="Show page-by-page progress.")
    return parser


def main() -> int:
    args = build_argument_parser().parse_args()
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s: %(message)s",
    )
    try:
        jobs = scrape_jobs(
            delay=args.delay,
            timeout=args.timeout,
            max_pages=args.max_pages,
            fetch_descriptions=not args.skip_descriptions,
        )
        csv_path, json_path = write_outputs(jobs, args.output_dir)
        database_path = args.database or args.output_dir / DATABASE_PATH.name
        inserted = save_jobs(jobs, database_path)
    except (OSError, ValueError, sqlite3.Error, pd.errors.PandasError) as exc:
        LOGGER.error("The scraper could not finish: %s", exc)
        return 1

    print(f"Scraped {len(jobs)} unique demo job listings.")
    print(f"CSV:     {csv_path}")
    print(f"JSON:    {json_path}")
    print(f"SQLite:  {database_path} ({inserted} new records)")
    return 0 if jobs else 1


if __name__ == "__main__":
    raise SystemExit(main())


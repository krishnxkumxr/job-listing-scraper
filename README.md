# Job Listing Scraper

A beginner-friendly Python scraper that collects the example listings from [Real Python's Fake Jobs practice site](https://realpython.github.io/fake-jobs/). It extracts job titles, companies, locations, public detail/application URLs, posted dates, and descriptions, then writes CSV, JSON, and SQLite outputs.

> **These are fictional practice listings, not real vacancies.** Real Python describes this site as an example with fake job postings that learners can freely scrape, and as a static practice site. Its “Apply” links lead to public job detail pages; they do not submit an application. The site's `robots.txt` endpoint returned 404 when checked, so this project relies on Real Python's explicit practice-site permission. It does not access other job boards or bypass logins, CAPTCHAs, or access controls.

## Features

- Extracts job titles, company names, locations, descriptions, application/detail URLs, and posted dates.
- Follows a standard next-page link if one is present. The current practice site has one listing page; the scraper stops when there is no next link.
- Uses regular expressions to collapse whitespace and clean text.
- Skips cards missing a title or stable detail URL, preserves other missing fields as null/blank, and deduplicates by application/detail URL.
- Uses a request timeout, descriptive User-Agent, request error handling, and a configurable delay between every HTTP request, including description pages.
- Exports to `output/jobs.csv` and `output/jobs.json`, and stores unique jobs in `output/jobs.db`.
- Uses Requests and Beautiful Soup; the source is static, so Selenium is not needed.

## Technologies

Python 3.10+, Requests, Beautiful Soup 4, pandas, regular expressions, CSV, JSON, SQLite, and Git.

## Installation

Clone the project and open its folder:

```bash
git clone https://github.com/krishnxkumxr/job-listing-scraper.git
cd job-listing-scraper
```

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run the scraper

Scrape all listing pages and fetch their public detail pages for descriptions:

```bash
python main.py --verbose
```

For a short run without detail-page requests:

```bash
python main.py --max-pages 1 --skip-descriptions --verbose
```

Set a longer delay or a different output folder with `--delay` and `--output-dir`:

```bash
python main.py --delay 1 --output-dir output
```

CSV and JSON are refreshed on each run. SQLite ignores records whose application/detail URL is already stored. Use `--help` to see all options.

## Sample output

The `output/` directory contains actual data fetched from the practice site when this repository was generated. The latest verified run collected 100 unique listings and descriptions; the CSV, JSON, and SQLite database each contain 100 records. Counts and contents can change if the site is updated. The record below is from the site's first listing:

```json
{
  "job_title": "Senior Python Developer",
  "company_name": "Payne, Roberts and Davis",
  "location": "Stewartbury, AA",
  "description": "Professional asset web application environmentally friendly detail-oriented asset. Coordinate educational dashboard agile employ growth opportunity. Company programs CSS explore role. Html educational grit web application. Oversea SCRUM talented support. Web Application fast-growing communities inclusive programs job CSS. Css discussions growth opportunity explore open-minded oversee. Css Python environmentally friendly collaborate inclusive role. Django no experience oversee dashboard environmentally friendly willing to learn programs. Programs open-minded programs asset.",
  "application_url": "https://realpython.github.io/fake-jobs/jobs/senior-python-developer-0.html",
  "source_url": "https://realpython.github.io/fake-jobs/",
  "posted_date": "2021-04-08"
}
```

The example title, company, location, and detail URL above are shown on the practice site's public listing page. The complete description is stored in the generated JSON, CSV, and database.

## Project structure

```text
job-listing-scraper/
├── scraper/
│   ├── __init__.py
│   ├── database.py       # SQLite schema and duplicate-safe inserts
│   ├── parser.py         # HTML parsing and text cleaning
│   └── scraper.py        # Requests, descriptions, pagination, errors
├── output/
│   ├── .gitkeep
│   ├── jobs.csv          # Real practice-site scrape
│   ├── jobs.json         # Real practice-site scrape
│   └── jobs.db           # Real practice-site scrape
├── config.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Screenshots

_Add a screenshot of the terminal summary or the exported CSV here after capturing it locally._

## How it works

1. `main.py` reads CLI options and coordinates the scrape and exports.
2. `scraper/scraper.py` requests the listing page, follows any next-page link, and optionally fetches each detail page politely.
3. `scraper/parser.py` extracts fields from the listing cards and descriptions from detail pages.
4. pandas writes CSV, Python's JSON module writes JSON, and `scraper/database.py` inserts records into SQLite with a unique URL constraint.

## Future improvements

- Add fixture-based parser tests and mocked request tests.
- Add retries with exponential backoff for temporary server failures.
- Add command-line filters for company, location, or title.
- Add a scheduled GitHub Actions workflow that refreshes data only when appropriate.
- Add a data quality report for missing descriptions and fields.

## Uploading future changes to GitHub

This repository is published at [github.com/krishnxkumxr/job-listing-scraper](https://github.com/krishnxkumxr/job-listing-scraper). From a clone, publish changes with:

```bash
git add .
git commit -m "Describe your changes"
git push
```


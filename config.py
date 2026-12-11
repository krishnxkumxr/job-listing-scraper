"""Settings for the Real Python Fake Jobs practice-site scraper."""

from pathlib import Path


BASE_URL = "https://realpython.github.io/fake-jobs/"
ALLOWED_HOST = "realpython.github.io"
USER_AGENT = (
    "Mozilla/5.0 (compatible; JobListingScraperLearningProject/1.0; "
    "+https://realpython.github.io/fake-jobs/)"
)
REQUEST_TIMEOUT = 15
REQUEST_DELAY = 0.25

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
CSV_PATH = OUTPUT_DIR / "jobs.csv"
JSON_PATH = OUTPUT_DIR / "jobs.json"
DATABASE_PATH = OUTPUT_DIR / "jobs.db"


"""Fetch listing and detail pages politely, following pagination if present."""

import logging
import time
from typing import Any
from urllib.parse import urlparse

import requests

from config import ALLOWED_HOST, BASE_URL, REQUEST_DELAY, REQUEST_TIMEOUT, USER_AGENT
from .parser import parse_description, parse_listing_page


LOGGER = logging.getLogger(__name__)
BASE_PATH = urlparse(BASE_URL).path.rstrip("/")


def _is_allowed_url(url: str) -> bool:
    """Allow only this practice site's job listing and detail paths."""
    parsed = urlparse(url)
    return (
        parsed.scheme == "https"
        and parsed.netloc == ALLOWED_HOST
        and (parsed.path.rstrip("/") == BASE_PATH or parsed.path.startswith(BASE_PATH + "/"))
    )


def scrape_jobs(
    start_url: str = BASE_URL,
    delay: float = REQUEST_DELAY,
    timeout: int = REQUEST_TIMEOUT,
    max_pages: int | None = None,
    fetch_descriptions: bool = True,
) -> list[dict[str, Any]]:
    """Scrape job cards and, by default, their public detail-page descriptions.

    The current practice site has a single listing page. The loop follows a
    normal next-page link if one is added, and stops safely on invalid URLs,
    repeated pages, missing cards, or request failures.
    """
    if delay < 0:
        raise ValueError("delay must be zero or greater")
    if max_pages is not None and max_pages < 1:
        raise ValueError("max_pages must be at least 1")
    if not _is_allowed_url(start_url):
        raise ValueError("start_url must be on the authorized Fake Jobs practice site")

    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    request_count = 0

    def polite_get(url: str) -> requests.Response:
        nonlocal request_count
        if request_count and delay:
            time.sleep(delay)
        response = session.get(url, timeout=timeout)
        request_count += 1
        response.raise_for_status()
        return response

    jobs: list[dict[str, Any]] = []
    visited_pages: set[str] = set()
    current_url: str | None = start_url

    try:
        while current_url and (max_pages is None or len(visited_pages) < max_pages):
            if not _is_allowed_url(current_url):
                LOGGER.warning("Stopping at an invalid or out-of-scope page URL: %s", current_url)
                break
            if current_url in visited_pages:
                LOGGER.warning("Stopping because a listing page URL repeated: %s", current_url)
                break
            visited_pages.add(current_url)

            LOGGER.info("Fetching listing page %d: %s", len(visited_pages), current_url)
            try:
                response = polite_get(current_url)
            except requests.RequestException as exc:
                LOGGER.error("Could not fetch listing page %s: %s", current_url, exc)
                break

            page_jobs, next_url = parse_listing_page(response.text, response.url)
            if not page_jobs:
                LOGGER.warning("No job cards found on %s; stopping pagination", current_url)
                break
            jobs.extend(page_jobs)
            current_url = next_url

        if fetch_descriptions:
            seen_details: set[str] = set()
            for job in jobs:
                detail_url = job["application_url"]
                if detail_url in seen_details or not _is_allowed_url(detail_url):
                    continue
                seen_details.add(detail_url)
                try:
                    LOGGER.info("Fetching job details: %s", detail_url)
                    detail_response = polite_get(detail_url)
                    job["description"] = parse_description(detail_response.text)
                    if job["description"] is None:
                        LOGGER.warning("No description element found at %s", detail_url)
                except requests.RequestException as exc:
                    LOGGER.warning("Could not fetch job details at %s: %s", detail_url, exc)
    finally:
        session.close()

    # Keep the first instance if a listing appears on more than one page.
    unique_jobs: dict[str, dict[str, Any]] = {}
    for job in jobs:
        unique_jobs.setdefault(job["application_url"], job)
    return list(unique_jobs.values())


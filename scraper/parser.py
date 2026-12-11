"""HTML parsing and text cleanup for the Fake Python Jobs practice site."""

import re
from typing import Any
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag


WHITESPACE_PATTERN = re.compile(r"\s+")
DETAIL_METADATA_PATTERN = re.compile(r"^(?:Location|Posted):", re.IGNORECASE)


def clean_text(value: str | None) -> str | None:
    """Collapse repeated whitespace and convert empty text to None."""
    if value is None:
        return None
    text = WHITESPACE_PATTERN.sub(" ", value).strip()
    return text or None


def _text(card: Tag, selector: str) -> str | None:
    """Return cleaned text for a selector inside one job card."""
    element = card.select_one(selector)
    return clean_text(element.get_text(" ", strip=True)) if element else None


def parse_listing_page(
    html: str, page_url: str
) -> tuple[list[dict[str, Any]], str | None]:
    """Parse job cards and an optional next-page link from one listing page."""
    soup = BeautifulSoup(html, "html.parser")
    jobs: list[dict[str, Any]] = []

    for card in soup.select("#ResultsContainer .card-content"):
        title = _text(card, "h2.title")
        company = _text(card, "h3.company")
        location = _text(card, "p.location")
        date_element = card.select_one("time[datetime]")
        posted_date = (
            clean_text(date_element.get("datetime"))
            if date_element
            else _text(card, "time")
        )

        # The practice site's Apply link opens the job's public detail page.
        apply_link = next(
            (
                link
                for link in card.select("a[href]")
                if clean_text(link.get_text(" ", strip=True))
                and clean_text(link.get_text(" ", strip=True)).casefold() == "apply"
            ),
            None,
        )
        application_url = (
            urljoin(page_url, apply_link.get("href"))
            if apply_link and apply_link.get("href")
            else None
        )

        # A title and stable detail URL identify a listing reliably.
        if not title or not application_url:
            continue

        jobs.append(
            {
                "job_title": title,
                "company_name": company,
                "location": location,
                "description": None,
                "application_url": application_url,
                "source_url": page_url,
                "posted_date": posted_date,
            }
        )

    next_link = soup.select_one("a[rel='next'], li.next a, a.next")
    next_url = (
        urljoin(page_url, next_link.get("href"))
        if next_link and next_link.get("href")
        else None
    )
    return jobs, next_url


def parse_description(html: str) -> str | None:
    """Extract the readable job description from a public detail page."""
    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one("div.content")
    if not content:
        return None

    paragraphs = [
        clean_text(paragraph.get_text(" ", strip=True))
        for paragraph in content.select("p")
    ]
    description = " ".join(
        text
        for text in paragraphs
        if text and not DETAIL_METADATA_PATTERN.match(text)
    )
    return clean_text(description or content.get_text(" ", strip=True))


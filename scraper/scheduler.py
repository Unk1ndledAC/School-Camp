"""
Scheduler: manages scraping jobs for all schools.
"""
import json
import logging
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import List, Optional

from .models import CampNotice, SCHOOL_REGISTRY
from .base_scraper import GenericScraper

logger = logging.getLogger(__name__)

DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "data", "results.json"
)


def load_existing_data() -> List[CampNotice]:
    """Load previously scraped notices from disk."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [CampNotice.from_dict(item) for item in data]
    except Exception as e:
        logger.error("Failed to load existing data: %s", e)
        return []


def save_data(notices: List[CampNotice]):
    """Persist notices to disk as JSON."""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump([n.to_dict() for n in notices], f, ensure_ascii=False, indent=2)
    logger.info("Saved %d notices to %s", len(notices), DATA_FILE)


def merge_notices(
    existing: List[CampNotice], new_items: List[CampNotice]
) -> List[CampNotice]:
    """Merge new notices into existing list, deduplicating by URL."""
    url_set = {n.url for n in existing if n.url}
    added = 0
    for item in new_items:
        if item.url and item.url not in url_set:
            existing.append(item)
            url_set.add(item.url)
            added += 1
    logger.info("Added %d new notices (total: %d)", added, len(existing))
    return existing


def scrape_school(school_code: str) -> List[CampNotice]:
    """Scrape a single school and return its notices."""
    if school_code not in SCHOOL_REGISTRY:
        logger.warning("Unknown school code: %s", school_code)
        return []
    scraper = GenericScraper(school_code)
    try:
        return scraper.scrape()
    except Exception as e:
        logger.error("[%s] Scrape failed: %s", school_code, e)
        return []


def scrape_school_with_dates(
    school_code: str, date_start: Optional[str] = None, date_end: Optional[str] = None
) -> List[CampNotice]:
    """Scrape a single school with optional date range filtering."""
    if school_code not in SCHOOL_REGISTRY:
        logger.warning("Unknown school code: %s", school_code)
        return []
    scraper = GenericScraper(school_code)
    scraper.date_start = date_start
    scraper.date_end = date_end
    try:
        return scraper.scrape()
    except Exception as e:
        logger.error("[%s] Scrape failed: %s", school_code, e)
        return []


def run_scraper(
    school_codes: Optional[List[str]] = None,
    max_workers: int = 3,
    notice_type: str = "all",
    verbose: bool = False,
    date_start: Optional[str] = None,
    date_end: Optional[str] = None,
) -> List[CampNotice]:
    """
    Run scrapers for the given schools (defaults to all registered schools).

    :param school_codes: list of school codes; None means all
    :param max_workers:  number of concurrent threads
    :param notice_type:  filter: all / summer / winter / exempt
    :param verbose:      print per-school results to stdout
    :param date_start:   filter notices published on or after this date (YYYY-MM-DD)
    :param date_end:     filter notices published on or before this date (YYYY-MM-DD)
    :return:             list of scraped CampNotice objects
    """
    if school_codes is None:
        school_codes = list(SCHOOL_REGISTRY.keys())

    logger.info("Starting scrape for %d schools...", len(school_codes))
    if date_start or date_end:
        logger.info("Date range: %s to %s", date_start or "(no limit)", date_end or "(no limit)")

    all_new: List[CampNotice] = []
    failed: List[str] = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_map = {
            executor.submit(scrape_school_with_dates, code, date_start, date_end): code
            for code in school_codes
        }
        for future in as_completed(future_map):
            code = future_map[future]
            try:
                results = future.result()
                all_new.extend(results)
                if verbose:
                    name = SCHOOL_REGISTRY.get(code, {}).get("name", code)
                    print(f"  ok {name}: {len(results)} notice(s)")
            except Exception as e:
                failed.append(code)
                logger.error("[%s] Exception: %s", code, e)

    if failed:
        logger.warning("Failed schools: %s", ", ".join(failed))

    if notice_type != "all":
        all_new = [n for n in all_new if n.notice_type == notice_type]

    return all_new


def run_full_pipeline(
    school_codes: Optional[List[str]] = None,
    notice_type: str = "all",
    max_workers: int = 3,
    verbose: bool = False,
    date_start: Optional[str] = None,
    date_end: Optional[str] = None,
) -> List[CampNotice]:
    """Full pipeline: scrape -> merge with existing -> save to disk."""
    existing = load_existing_data()
    new_items = run_scraper(
        school_codes, max_workers, notice_type, verbose, date_start, date_end
    )
    merged = merge_notices(existing, new_items)
    save_data(merged)
    return merged

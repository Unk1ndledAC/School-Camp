"""
Base scraper with robust HTML parsing, SSL bypass support, and auto encoding detection.
"""
import logging
import random
import re
import ssl
import time
import warnings
from abc import ABC, abstractmethod
from typing import List, Optional
from urllib.parse import urljoin, urlparse

import requests
import urllib3
from bs4 import BeautifulSoup

from .models import CampNotice, KEYWORDS, SCHOOL_REGISTRY

# Suppress SSL warnings globally (many university sites use self-signed certs)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
warnings.filterwarnings("ignore", message="Unverified HTTPS request")

logger = logging.getLogger(__name__)

# Minimum title length to be considered a real notice
MIN_TITLE_LEN = 6

# How many characters of page text to include as summary
SUMMARY_MAX = 300


class BaseScraper(ABC):
    """Abstract base class for all school scrapers."""

    def __init__(self, school_code: str):
        self.school_code = school_code
        info = SCHOOL_REGISTRY.get(school_code, {})
        self.school_name = info.get("name", school_code)
        self.is_985 = info.get("is_985", False)
        self.is_211 = info.get("is_211", False)
        self.search_urls = info.get("search_urls", [])
        self.base_url = info.get("base_url", "")
        self.ssl_verify = info.get("ssl_verify", True)
        self.timeout = info.get("timeout", 15)

        # Per-school custom headers (optional, merged into session headers)
        custom_headers = info.get("headers", {})
        self.session = requests.Session()
        self.session.headers.update(self._ua_headers())
        if custom_headers:
            self.session.headers.update(custom_headers)

        self.delay_min = 1.5
        self.delay_max = 4.0

        # Date range filter (default: scrape notices from last 2 years)
        # Set to None to disable date filtering
        self.date_start = None  # Format: "YYYY-MM-DD"
        self.date_end = None    # Format: "YYYY-MM-DD"

    # ------------------------------------------------------------------
    # HTTP helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _ua_headers() -> dict:
        return {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }

    def _sleep(self):
        time.sleep(random.uniform(self.delay_min, self.delay_max))

    def _fetch(self, url: str, timeout: Optional[int] = None) -> Optional[BeautifulSoup]:
        """Fetch URL and return a BeautifulSoup object, or None on failure."""
        self._sleep()
        try:
            resp = self.session.get(
                url,
                timeout=timeout or self.timeout,
                verify=self.ssl_verify,
                allow_redirects=True,
            )
            resp.raise_for_status()
            # Auto-detect encoding; fall back to utf-8 then gbk
            enc = resp.apparent_encoding or "utf-8"
            try:
                text = resp.content.decode(enc, errors="replace")
            except (LookupError, UnicodeDecodeError):
                text = resp.content.decode("utf-8", errors="replace")
            return BeautifulSoup(text, "lxml")
        except requests.exceptions.SSLError as e:
            # Retry once without SSL verification
            if self.ssl_verify:
                logger.debug(
                    "[%s] SSL error, retrying without verify: %s", self.school_name, e
                )
                self.ssl_verify = False
                return self._fetch(url, timeout)
            logger.warning("[%s] SSL error on %s: %s", self.school_name, url, e)
            return None
        except Exception as e:
            logger.warning("[%s] Fetch failed %s: %s", self.school_name, url, e)
            return None

    # ------------------------------------------------------------------
    # Parsing utilities
    # ------------------------------------------------------------------

    def _abs_url(self, href: str, page_url: str) -> str:
        """Convert relative href to absolute URL."""
        if not href:
            return ""
        href = href.strip()
        if href.startswith(("http://", "https://")):
            return href
        if href.startswith("//"):
            parsed = urlparse(page_url)
            return f"{parsed.scheme}:{href}"
        if href.startswith("/"):
            parsed = urlparse(self.base_url or page_url)
            return f"{parsed.scheme}://{parsed.netloc}{href}"
        return urljoin(page_url, href)

    def detect_type(self, title: str, content: str = "") -> str:
        """Classify a notice as summer/winter/exempt/other."""
        text = (title + " " + content)
        for ntype, kws in KEYWORDS.items():
            for kw in kws:
                if kw in text:
                    return ntype
        return "other"

    @staticmethod
    def extract_date(text: str) -> Optional[str]:
        """Extract first YYYY-MM-DD style date from a text fragment."""
        patterns = [
            r"(\d{4})[^\d](\d{1,2})[^\d](\d{1,2})",
            r"(\d{4})-(\d{2})-(\d{2})",
        ]
        for pat in patterns:
            m = re.search(pat, text)
            if m:
                try:
                    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
                    if 2015 <= y <= 2035 and 1 <= mo <= 12 and 1 <= d <= 31:
                        return f"{y:04d}-{mo:02d}-{d:02d}"
                except Exception:
                    continue
        return None

    def extract_deadline(self, content: str) -> Optional[str]:
        """Try to extract the application deadline from notice body text."""
        triggers = [
            r"(?:\u622a\u6b62|\u62a5\u540d\u622a\u6b62|\u7533\u8bf7\u622a\u6b62)"
            r"[^\d]{0,10}(\d{4}[^\d]\d{1,2}[^\d]\d{1,2})",
            r"(\d{4}[^\d]\d{1,2}[^\d]\d{1,2})\s*"
            r"(?:\u524d|\u4e4b\u524d)(?:\u62a5\u540d|\u7533\u8bf7)",
        ]
        for pat in triggers:
            m = re.search(pat, content)
            if m:
                result = self.extract_date(m.group(1))
                if result:
                    return result
        return None

    def _is_nav_link(self, text: str, href: str) -> bool:
        """Return True if the link looks like site navigation (not a notice)."""
        nav_keywords = [
            "home", "about", "contact", "login", "english",
            "mailto:", "javascript:", "#",
            "\u9996\u9875", "\u673a\u6784\u7b80\u4ecb", "\u73b0\u4efb\u9886\u5bfc",
            "\u8054\u7cfb\u65b9\u5f0f", "\u7ad9\u5185\u641c\u7d22",
        ]
        if not text or len(text) < MIN_TITLE_LEN:
            return True
        href_lower = href.lower()
        for kw in nav_keywords:
            if kw in href_lower or kw in text.lower():
                return True
        # Pure anchor or mailto
        if href_lower.startswith(("mailto:", "javascript:", "#")):
            return True
        return False

    # ------------------------------------------------------------------
    # Notice list page parsing (multi-strategy)
    # ------------------------------------------------------------------

    def _is_within_date_range(self, pub_date: Optional[str]) -> bool:
        """Check if a notice date is within the configured date range.

        Default behavior: no date filtering (returns True for all dates).
        Set date_start/date_end to filter notices by publish date.
        Date format: "YYYY-MM-DD"
        """
        if not pub_date:
            return True
        if self.date_start and pub_date < self.date_start:
            return False
        if self.date_end and pub_date > self.date_end:
            return False
        return True

    def _parse_list_page(self, soup: BeautifulSoup, page_url: str) -> List[CampNotice]:
        """
        Multi-strategy parser that works for the majority of Chinese university
        graduate school websites.  Tries CSS selectors from most to least specific.
        """
        candidates: List[dict] = []

        # Strategy 1: common list containers
        list_selectors = [
            "ul.newslist li",
            "ul.list li",
            "ul.notice-list li",
            "div.list li",
            "div.newslist li",
            ".article-list li",
            ".news-list li",
            ".content-list li",
            "table.list tr",
            ".noticeList li",
            "ul li",
        ]
        found_items = []
        for sel in list_selectors:
            items = soup.select(sel)
            if len(items) >= 3:
                found_items = items
                break

        # Strategy 2: fall back to scanning all <a> tags
        if not found_items:
            found_items = soup.find_all("a", href=True)

        for item in found_items:
            # Locate the <a> tag
            a_tag = (
                item if item.name == "a"
                else item.find("a", href=True)
            )
            if not a_tag:
                continue

            title = a_tag.get_text(strip=True)
            href = a_tag.get("href", "").strip()
            if self._is_nav_link(title, href):
                continue

            abs_href = self._abs_url(href, page_url)

            # Date: look in sibling / parent text
            container_text = item.get_text(" ", strip=True) if item.name != "a" else ""
            pub_date = self.extract_date(container_text)

            candidates.append(
                {"title": title, "url": abs_href, "pub_date": pub_date}
            )

        # Filter to only target-type notices within date range
        notices = []
        for c in candidates:
            ntype = self.detect_type(c["title"])
            if ntype == "other":
                continue
            # Skip notices outside the configured date range
            if not self._is_within_date_range(c["pub_date"]):
                continue
            notices.append(
                CampNotice(
                    school_name=self.school_name,
                    school_code=self.school_code,
                    department="",
                    title=c["title"],
                    notice_type=ntype,
                    publish_date=c["pub_date"],
                    deadline=None,
                    url=c["url"],
                    summary="",
                    is_985=self.is_985,
                    is_211=self.is_211,
                )
            )
        return notices

    # ------------------------------------------------------------------
    # Abstract interface
    # ------------------------------------------------------------------

    @abstractmethod
    def scrape(self) -> List[CampNotice]:
        """Subclasses override this."""


class GenericScraper(BaseScraper):
    """
    Generic scraper that uses the multi-strategy parser.
    Works for most universities without a dedicated adapter.
    """

    def scrape(self) -> List[CampNotice]:
        results: List[CampNotice] = []
        for url in self.search_urls:
            logger.info("[%s] Fetching: %s", self.school_name, url)
            soup = self._fetch(url)
            if soup is None:
                continue
            found = self._parse_list_page(soup, url)
            results.extend(found)
            logger.info("[%s] Found %d matching notices", self.school_name, len(found))
        return results

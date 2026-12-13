"""Pure HTML parsing and HTTP retrieval."""

from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


@dataclass(frozen=True, slots=True)
class PageInfo:
    """A page title and links in first-occurrence order."""

    title: str
    links: tuple[str, ...]

    @property
    def link_count(self) -> int:
        return len(self.links)


class FetchError(Exception):
    """A failed page request, including its URL and reason."""

    def __init__(self, url: str, reason: str) -> None:
        self.url = url
        self.reason = reason
        super().__init__(f"Could not fetch {url}: {reason}")


def parse_html(html: str, base_url: str) -> PageInfo:
    """Extract a trimmed title and unique absolute HTTP(S) links without I/O."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text().strip() if soup.title is not None else ""
    links: dict[str, None] = {}
    for anchor in soup.find_all("a"):
        href = str(anchor.get("href") or "").strip()
        if not href or href.startswith("#"):
            continue
        try:
            absolute_url = urljoin(base_url, href)
            parsed = urlsplit(absolute_url)
        except ValueError:
            continue
        if parsed.scheme in {"http", "https"} and parsed.netloc:
            links.setdefault(absolute_url, None)
    return PageInfo(title, tuple(links))


@dataclass(frozen=True, slots=True)
class WebInfoExtractor:
    """Fetch a page with a timeout, then pass its HTML to the pure parser."""

    timeout: float = 10.0

    def extract(self, url: str) -> PageInfo:
        """Return extracted information or raise FetchError on a failed request."""
        try:
            with requests.get(url, timeout=self.timeout) as response:
                if not 200 <= response.status_code < 300:
                    raise FetchError(url, f"HTTP {response.status_code}")
                return parse_html(response.text, response.url)
        except requests.RequestException as error:
            raise FetchError(url, str(error)) from error

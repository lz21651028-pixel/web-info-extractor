"""Command-line argument handling and text output."""

import sys

from web_info_extractor.core import FetchError, WebInfoExtractor


def main() -> int:
    """Run one extraction and return a process exit status."""
    if len(sys.argv) != 2:
        print("Usage: web-info-extractor <url>", file=sys.stderr)
        return 2
    try:
        page = WebInfoExtractor().extract(sys.argv[1])
    except FetchError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Title: {page.title}")
    print(f"Links: {page.link_count}")
    for link in page.links:
        print(f"- {link}")
    return 0

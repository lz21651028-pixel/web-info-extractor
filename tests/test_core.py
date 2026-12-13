"""Parser contracts and HTTP success/failure behavior."""

from unittest.mock import Mock

import pytest
import requests

from web_info_extractor.core import FetchError, WebInfoExtractor, parse_html


def test_normal_page_extracts_trimmed_title_and_absolute_links() -> None:
    html = """
        <title> \n Course &amp; Tools \n </title>
        <a href="https://example.test/a">A</a>
        <a href="http://other.test/b">B</a>
    """
    page = parse_html(html, "https://example.test/")
    assert page.title == "Course & Tools"
    assert page.links == ("https://example.test/a", "http://other.test/b")
    assert page.link_count == 2


@pytest.mark.parametrize(
    "html", ["<p>No title</p>", "<title></title>", "<title> \n </title>"]
)
def test_absent_or_empty_title_returns_empty_string(html: str) -> None:
    assert parse_html(html, "https://example.test/").title == ""


@pytest.mark.parametrize(
    "html",
    [
        "",
        "<title>Only text</title><p>No anchors</p>",
        '<a>Missing</a><a href="">Empty</a><a href="  ">Whitespace</a>',
        '<a href="#">Top</a><a href="#section">Section</a>',
        '<a href="mailto:a@b.test">Mail</a><a href="javascript:void(0)">JS</a>',
        '<a href="tel:123">Phone</a><a href="ftp://files.test/a">FTP</a>',
        '<a href="data:text/plain,abc">Data</a><a href="http://">No host</a>',
        '<a href="http://[invalid">Broken IPv6</a>',
    ],
)
def test_page_without_valid_links_returns_zero(html: str) -> None:
    page = parse_html(html, "https://example.test/path/index.html")
    assert page.links == ()
    assert page.link_count == 0


def test_relative_urls_and_deduplication_preserve_first_seen_order() -> None:
    html = """
        <a href=" /docs ">Docs</a>
        <a href="../guide">Guide</a>
        <a href="https://example.test/docs">Duplicate docs</a>
        <a href="//cdn.test/file">CDN</a>
        <a href="?q=1">Query</a>
        <a href="../guide">Duplicate guide</a>
        <a href="http://other.test/">Other</a>
        <a href=" #section ">Local fragment</a>
        <a href="mailto:user@example.test">Mail</a>
    """
    page = parse_html(html, "https://example.test/path/index.html")
    assert page.links == (
        "https://example.test/docs",
        "https://example.test/guide",
        "https://cdn.test/file",
        "https://example.test/path/index.html?q=1",
        "http://other.test/",
    )
    assert page.link_count == 5


@pytest.mark.parametrize("timeout", [10.0, 2.5])
def test_http_success_uses_timeout_and_final_response_url(
    http_get: Mock, timeout: float
) -> None:
    page = WebInfoExtractor(timeout=timeout).extract("https://example.test/start")
    assert page.title == "Page"
    assert page.links == ("https://example.test/final/item",)
    http_get.assert_called_once_with("https://example.test/start", timeout=timeout)


@pytest.mark.parametrize("status_code", [199, 301, 400, 404, 500, 503])
def test_non_2xx_response_raises_clear_fetch_error(
    http_get: Mock, response: requests.Response, status_code: int
) -> None:
    response.status_code = status_code
    with pytest.raises(FetchError, match=f"HTTP {status_code}") as caught:
        WebInfoExtractor().extract("https://example.test/fail")
    assert caught.value.url == "https://example.test/fail"
    assert caught.value.reason == f"HTTP {status_code}"


@pytest.mark.parametrize(
    "error",
    [
        requests.Timeout("request timed out"),
        requests.ConnectionError("network unavailable"),
        requests.HTTPError("bad HTTP response"),
        requests.TooManyRedirects("redirect loop"),
        requests.exceptions.InvalidURL("invalid URL"),
    ],
)
def test_request_exception_is_wrapped_with_url_and_original_cause(
    http_get: Mock, error: requests.RequestException
) -> None:
    http_get.side_effect = error
    with pytest.raises(FetchError, match="Could not fetch") as caught:
        WebInfoExtractor().extract("https://example.test/fail")
    assert caught.value.url == "https://example.test/fail"
    assert caught.value.reason == str(error)
    assert caught.value.__cause__ is error


def test_unstubbed_requests_are_blocked_before_network_access() -> None:
    with pytest.raises(AssertionError, match="Real HTTP requests are forbidden"):
        requests.get("https://example.test/", timeout=1)

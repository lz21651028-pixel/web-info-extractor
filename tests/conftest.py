"""Offline HTTP fixtures shared by all tests."""

from unittest.mock import Mock

import pytest
import requests


@pytest.fixture(autouse=True)
def block_real_http(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        requests.sessions.Session,
        "request",
        Mock(side_effect=AssertionError("Real HTTP requests are forbidden in tests")),
    )


@pytest.fixture
def response() -> requests.Response:
    result = requests.Response()
    result.status_code = 200
    result.url = "https://example.test/final/index.html"
    result.encoding = "utf-8"
    result._content = b'<title> Page </title><a href="item">Item</a>'
    result._content_consumed = True
    return result


@pytest.fixture
def http_get(monkeypatch: pytest.MonkeyPatch, response: requests.Response) -> Mock:
    stub = Mock(return_value=response)
    monkeypatch.setattr(requests, "get", stub)
    return stub

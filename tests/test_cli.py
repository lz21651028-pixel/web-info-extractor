"""Console entry point, exact output, and exit statuses."""

import sys
from importlib.metadata import entry_points
from unittest.mock import Mock

import pytest
import requests

from web_info_extractor.cli import main


def test_installed_console_script_resolves_to_main() -> None:
    entry = next(
        item
        for item in entry_points(group="console_scripts")
        if item.name == "web-info-extractor"
    )
    assert entry.load() is main


def test_cli_prints_exact_title_count_and_link_order(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    http_get: Mock,
    response: requests.Response,
) -> None:
    response._content = (
        '<title> 测试 &amp; Links </title>'
        '<a href="/b">B</a><a href="/a">A</a><a href="/b">B again</a>'
    ).encode("utf-8")
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "https://example.test/"])
    assert main() == 0
    output = capsys.readouterr()
    assert output.out == (
        "Title: 测试 & Links\nLinks: 2\n"
        "- https://example.test/b\n- https://example.test/a\n"
    )
    assert output.err == ""


def test_cli_without_title_or_links_prints_only_two_lines(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    http_get: Mock,
    response: requests.Response,
) -> None:
    response._content = b'<a href="#">Top</a>'
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "https://example.test/"])
    assert main() == 0
    output = capsys.readouterr()
    assert output.out == "Title: \nLinks: 0\n"
    assert output.err == ""


def test_cli_reports_fetch_failure_on_stderr_only(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    http_get: Mock,
) -> None:
    http_get.side_effect = requests.Timeout("request timed out")
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "https://example.test/"])
    assert main() == 1
    output = capsys.readouterr()
    assert output.out == ""
    assert output.err == (
        "Error: Could not fetch https://example.test/: request timed out\n"
    )


@pytest.mark.parametrize("arguments", [[], ["https://a.test/", "https://b.test/"]])
def test_cli_rejects_wrong_argument_count(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    arguments: list[str],
) -> None:
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", *arguments])
    assert main() == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert output.err == "Usage: web-info-extractor <url>\n"

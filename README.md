# web-info-extractor

Fetch one web page and print its title and unique HTTP(S) links in first-seen
order. Python 3.12+ and `uv` are required.

```text
uv sync
uv run web-info-extractor https://example.com
```

Successful output contains `Title: <title>`, `Links: <count>`, and one
`- <absolute URL>` line per link. A missing title is an empty string; a page
without valid links prints `Links: 0` and no link lines.

Relative URLs use the final response URL as their base. Empty and fragment-only
references and non-HTTP(S) links are discarded. Exact resolved URL duplicates
are removed without changing order. Requests use a 10-second connect/read
timeout. Fetch failures go to standard error with exit status 1; an incorrect
argument count returns status 2.

The pure parser and HTTP extractor live in `src/web_info_extractor/core.py`;
the command-line entry point lives in `src/web_info_extractor/cli.py`.

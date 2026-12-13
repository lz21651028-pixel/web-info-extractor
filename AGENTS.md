# Project instructions

## Goal
Build a small command-line tool that fetches a web page and extracts its title
and unique HTTP(S) links in their original order. Keep HTML parsing separate
from HTTP requests, use a request timeout, and report fetching failures clearly.

## Tools and layout
- Use `uv` for project management and dependency installation.
- Use `requests` for HTTP and `beautifulsoup4` for HTML parsing.
- Keep the package in `src/web_info_extractor/`.
- Put parsing and fetching in `core.py`, and command-line handling in `cli.py`.
- Configure the command entry point in `pyproject.toml`; keep `uv.lock` tracked
  once dependencies are installed.

## Coding rules
- Use Python 3.12+, four-space indentation, descriptive names, and type hints.
- Keep the implementation small: at most 150 effective business-code lines.
- Return an empty title when absent, resolve relative links, filter unsupported
  schemes and fragment-only references, and deduplicate without reordering.
- Print only `Title: ...`, `Links: ...`, and one `- ...` line per extracted link
  on successful command-line execution.

## Development behavior
- Work only in this independent repository. Do not read or reuse old HW3 files.
- Implement only the requested scope; do not invent results or suppress errors.
- Follow the six requested stages and commit immediately after each stage.
- Keep temporary files out of Git. Work locally; do not push, create a PR, or
  write a course report.
- Record actual validation results and disclose any failed or unperformed check.

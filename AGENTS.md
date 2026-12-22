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
- Preserve the completed six-stage HW3 history. Commit subsequent work when
  its changes have been reviewed and verified.
- Keep temporary files out of Git. Push project changes only when authorized;
  submit course reports through a separate course repository when authorized.
- Record actual validation results and disclose any failed or unperformed check.

## Implemented structure
```text
.
|-- .gitignore                  # virtual environments, caches, build output
|-- .pre-commit-config.yaml     # repository-local Ruff checks
|-- .dockerignore               # excludes local environments and caches
|-- .github/workflows/ci.yml    # test, lint, package and container build
|-- .python-version             # Python 3.12
|-- AGENTS.md                   # development instructions
|-- Dockerfile                  # reproducible Linux test container
|-- README.md                   # usage and behavior
|-- pyproject.toml              # metadata, dependencies, entry point, checks
|-- uv.lock                     # resolved dependency versions
|-- scripts/verify_wheel.py     # independent installation smoke check
|-- src/web_info_extractor/
|   |-- __init__.py             # package description
|   |-- core.py                 # PageInfo, FetchError, parse_html, WebInfoExtractor
|   `-- cli.py                  # main(), exact output, exit statuses
`-- tests/
    |-- conftest.py             # HTTP stubs and automatic real-HTTP blocker
    |-- test_core.py            # parsing, URL order, timeout, HTTP errors
    `-- test_cli.py             # installed entry point, output, exit statuses
```
`parse_html()` must remain free of network access. `WebInfoExtractor.extract()`
uses the final response URL for relative links, rejects non-2xx responses, and
wraps Requests exceptions with the requested URL and original cause.

## Tests and coverage
```text
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
```
- Require 100% statement coverage and at least 50% branch coverage for the whole
  business package. The current suite reaches 100% for both metrics.
- Cover normal/missing titles, empty/invalid links, URL resolution, stable
  deduplication, request failures, and command-line success/failure formatting.
- All automated HTTP calls must be mocked or stubbed. The autouse fixture blocks
  unstubbed Requests calls before network access. Never disable that guard to
  make a test pass. Perform any live demonstration separately from pytest.
- Do not use coverage exclusions, omit settings, or `pragma: no cover` markers.

## Quality checks
```text
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```
Ruff uses an 88-character line length and lint rules E4, E7, E9, and F. To fix
formatting, run `uv run ruff format .`, then repeat checks and tests.
Install the Git hook once per checkout with `uv run pre-commit install`.
Both local hooks invoke the project tools through `uv`; `uv` must be on
PATH. They run on every commit, including documentation-only commits, and check
the whole repository without editing files.

## Before committing
1. Inspect `git status --short` and `git diff`; stage only the intended files.
2. Run the three quality-check commands above and the coverage command.
3. Confirm coverage requirements and exact command-line output still hold.
4. Inspect `git diff --cached --check` and `git diff --cached --stat`.
5. Commit the completed stage normally and allow the installed hooks to run.
   Do not bypass hooks, rewrite the six stages, or push without user approval.
6. Verify the commit with `git log -1 --oneline` and leave a clean working tree.

## Build and CI
Run `uv build` and validate the wheel in a separate environment outside this
checkout using `scripts/verify_wheel.py`. Keep generated packages out of Git.
The Dockerfile installs the locked runtime and development dependencies and
starts the full offline pytest suite by default. On a machine with Docker, run:

```text
docker build -t web-info-extractor:0.1.0 .
docker images web-info-extractor
docker run --rm web-info-extractor:0.1.0
```

The GitHub Actions workflow also runs these commands and tests the container
without network access. Verify a successful workflow and the two Python
package artifacts before recording remote results.

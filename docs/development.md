# Developer guide

## Setup

Python 3.10–3.13 and Node 20+ are the CI targets. Create a virtual environment,
then `python -m pip install -e '.[dev]'`. The browser needs no build step or
JavaScript dependencies. Package data includes the glossary, reference catalog,
and web assets.

```bash
ruff check .
ruff format --check .
pytest --cov-fail-under=85
python benchmarks/evaluate.py
syllabusguard serve
# In another terminal:
SYLLABUSGUARD_TEST_URL=http://127.0.0.1:8000 node --test sdk/test.js
```

Python tests generate real PDF and DOCX fixtures in memory, test all four formats
through HTTP, exercise CLI subprocess exit codes, validate schema and graphs,
and check multilingual evidence and hostile/oversized inputs. SDK tests include
mock transport behavior and optional real JSON/multipart requests.

## Repository map

- `src/syllabusguard/models.py`: strict shared contracts
- `engine.py`: matching, scoring, prerequisite gaps, reference lookup
- `documents.py`: document decoding and one-topic-per-line conversion
- `api.py`: FastAPI routes, body limit, safe error responses, static assets
- `cli.py`: analysis and local serving
- `web/`: accessible, responsive vanilla HTML/CSS/JS interface
- `data/`: packaged glossary and catalog
- `sdk/`: dependency-free JS client
- `tests/`, `benchmarks/`: behavioral checks and synthetic fixtures
- `action.yml`: reusable Linux composite Action

## Release

1. Review test, audit, benchmark and package results. Confirm public API changes
   and update version in pyproject, Python report/API/CLI metadata, SDK, and UI.
2. Build: `python -m build`; validate: `python -m twine check dist/*`.
3. Install the wheel into a clean virtual environment and exercise CLI and web
   assets. Check the sdist includes license, tests, docs, examples and benchmark.
4. Confirm ownership/availability of the PyPI name `syllabusguard`. Configure
   PyPI Trusted Publishing for this repository's `release.yml` and environment
   `pypi`. Configure that GitHub environment with required reviewers.
5. Only after review, create/push a version tag such as `v0.1.0`. The release
   workflow verifies tag/version, tests, builds and publishes via OIDC. No PyPI
   token belongs in this repository.
6. The SDK can be packaged with `npm pack ./sdk`. Publication of
   `@syllabusguard/sdk` requires separate npm scope ownership and authentication;
   no npm publication is automated in v0.1.0.

This task prepares source and publication machinery; it does not claim that
either registry name is reserved or that a release has been published.

CI permissions default to read-only. Release identity-token permission is scoped
to the publication job. Third-party workflow actions are pinned by commit SHA.
Maintain dependency ranges and review resolved versions regularly; this library
does not ship a platform-specific environment lockfile.

## Versioning

The v0.1 API is alpha. Document incompatible output/schema/scoring changes in
CHANGELOG.md and release notes; revise fixtures intentionally rather than
silently adjusting expected values to pass tests. “Covered” semantics must remain
visible to end users.

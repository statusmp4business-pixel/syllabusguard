# v0.1.0 implementation verification

Recorded on 2026-11-29 (Asia/Kolkata). These are observed checks, not adoption or
educational accuracy claims.

| Check | Observed result |
| --- | --- |
| Python tests on Python 3.12.14 | 68 passed |
| Python statement coverage | 96.26% (85% enforced minimum) |
| SDK tests on Node 24.22.3 | 6 passed, including live JSON and multipart API calls |
| Synthetic behavior benchmark | 24/24 expected statuses; English 9, Malayalam 6, Hindi 7, mixed 2 |
| Ruff lint and format | Passed |
| Browser JS syntax check | Passed |
| Python wheel and sdist build | Passed |
| Twine distribution validation | Both artifacts passed |
| Clean wheel installation | CLI example/75% threshold, API import, glossary/catalog/web assets passed |
| SDK npm tarball | Built with module, README, package metadata and Apache license |
| Dependency vulnerability audit | No known vulnerabilities in the resolved development environment after pip upgrade |
| YAML syntax | Action and both workflows parsed |
| Interactive browser QA | Blocked: Cloud browser runtime unavailable |

## What the tests cover

- English/Malayalam/Hindi normalized aliases, Unicode marks, exact boundaries,
  missing/partial evidence, later exact matches and overlapping text windows.
- Weighted scoring, prerequisite gaps, cycle/unknown-ID validation, safe catalog
  copies, and absence of suggestions for unmapped topics.
- Valid UTF-8 text/Markdown, generated text PDF, generated DOCX paragraphs/tables.
- Corrupt files, wrong extensions, invalid encoding, empty and excessive text,
  oversized uploads, page limits, encrypted/scanned PDF and oversized DOCX ZIP.
- JSON and multipart HTTP flows, security response headers, safe validation
  errors, traversal rejection and actual body limits without Content-Length.
- CLI JSON output, report files, threshold exit codes, invalid input, local serve
  defaults; JS payloads, filenames, errors, cancellation-signal forwarding and
  live HTTP requests.

## Security review

Reviewed request/body boundaries, file decoding, no server-path/URL API inputs,
no extraction to filesystem, static routing, browser textContent use and HTTPS
reference links, CSP/response headers, shell-input quoting, CI permissions and
release secret handling. Found and corrected an outdated development pip through
an upgrade, then reran the vulnerability audit successfully.

This is a code review and dependency audit, not a penetration test or independent
security certification. Untrusted parser resource isolation, authentication, TLS,
concurrency/rate/time limits and deployment log policies remain operator duties.
PDF expanded-size checks happen after decompression. See SECURITY.md.

## Remaining verification and release prerequisites

- The cloud browser failed to initialize twice with “Browser runtime unavailable.”
  Visual layout, responsive behavior, file-picker UX, download UX and assistive
  technology behavior were not verified interactively. HTTP/static integration
  and JavaScript syntax checks passed.
- Python 3.10, 3.11, 3.13 and Node 20 are configured in GitHub CI; local execution
  used Python 3.12 and Node 24. Remote CI results should be reviewed on the PR.
- A Starlette deprecation warning advises replacing its HTTPX test transport in a
  future release; all current tests pass. This is a test-tool warning.
- PyPI Trusted Publishing, the protected GitHub pypi environment, package-name
  availability/ownership, and an approved version tag must be configured before
  publication. npm scope ownership is likewise unverified. Nothing was published.
- Glossary translations await independent native-speaker/educator review.
  References are linked metadata; no external book text or claims were verified.
- The synthetic benchmark measures contract stability, not real-world accuracy
  or student learning. No external educational evaluation has been conducted.

A build initially emitted metadata 2.5 that the selected Twine version rejected.
Constraining Hatchling to the compatible 1.27 series fixed validation; both final
distributions passed. The npm cache was redirected to a writable temporary
directory for packaging in this sandbox.

# Security policy

## Supported version

Only the latest 0.1.x release is intended to receive fixes. No response-time or
commercial support guarantee is offered.

## Report a vulnerability

Use the repository's private **Report a vulnerability** feature if the maintainer
has enabled it:
https://github.com/statusmp4business-pixel/syllabusguard/security/advisories/new

If private reporting is unavailable, open a minimal issue requesting a private
contact channel without posting exploit details, private documents or secrets.
Do not put real student information in public issues.

## Threat model and deployment

This is a local-first educational tool. It has no authentication or rate
limiting. The CLI binds the web service to loopback by default. Network exposure
requires TLS, an authenticated gateway, concurrency/rate limits, and isolated
workers with CPU, memory, file and time budgets.

PDF and DOCX parsers process untrusted complex formats. Limits on input size,
page count, extracted characters, ZIP members and expanded bytes reduce ordinary
resource exhaustion, but are **not a sandbox**. PDF streams may allocate memory
before the expanded-size check. DOCX checks declared ZIP metadata before parsing.
A malicious document can still exploit parser bugs or consume resources.
Run hostile-document processing in a constrained disposable process/container.

The API accepts bytes and text, never server paths or remote URLs. ZIP members
are not extracted to disk. It does not execute uploaded code or fetch references.
Multipart uploads can temporarily spool to the host's temporary directory;
files are closed after processing. Protect and manage that directory.

The browser renders untrusted strings with textContent, restricts reference links
to HTTPS and applies a same-origin CSP. The API bounds streamed request bodies
without trusting Content-Length, suppresses detailed validation inputs and parser
tracebacks, and sends no-store/nosniff/frame-denial headers. No CORS wildcard is
enabled. Avoid logging sensitive request bodies in deployment infrastructure.

## Maintenance

Run `pip-audit --local --skip-editable` in the project environment. Update pip
itself as well as runtime dependencies. An audit passing on one day cannot
guarantee that no vulnerability exists. CI runs an audit on the resolved package
environment. Third-party Actions are pinned, shell inputs are quoted environment
variables, and CI has read-only permissions except the OIDC publication job.

See [validation](docs/validation.md) for the actual review and audit results.

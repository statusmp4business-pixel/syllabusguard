# Contributing

Start with a focused issue or pull request describing the educational problem,
expected behavior and a reproducible example without personal data.
Development setup and checks are in [docs/development.md](docs/development.md).

1. Branch from main and keep changes reviewable.
2. Add meaningful tests for behavior changes and failure paths.
3. Run Python tests, Ruff, the benchmark and SDK tests. Exercise the UI when
   changing it; inspect keyboard use and narrow layouts.
4. Explain limitations, especially changes in coverage or language matching.
5. Submit a PR describing the problem, implementation and actual validation.

Translations require a source or speaker-review explanation, a normalized match
test, and a negative example where possible. Do not claim language-wide semantic
support for a few new aliases. Reference additions need accurate public metadata
and stable HTTPS links; do not bundle copyrighted textbooks.

Benchmark contributions must be original or explicitly licensed, contain no
student identifiers, and explain labeling. Separate human relevance judgments
from the deterministic engine's expected status.

Security reports follow SECURITY.md. Keep interactions respectful and follow
CODE_OF_CONDUCT.md. By contributing, you agree your contribution is licensed
under Apache 2.0; no contributor license agreement is currently required.
Maintainers should review changes before merging, with special attention to
parsing, dependency, workflow and scoring changes.

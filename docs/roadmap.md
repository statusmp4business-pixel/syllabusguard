# Development and community roadmap

These are proposals, not promises or evidence of adoption. There are no claimed
users, downloads, partner institutions, or external contributors.

## v0.1 foundation — implemented

- Deterministic evidence reports, weighted topics and prerequisite gaps.
- Bounded extraction, multilingual glossary, offline reference catalog.
- CLI, local web interface, API, JS SDK, GitHub Action.
- Regression tests, synthetic benchmark, package/release workflows and policies.

## v0.1.x — hardening and feedback

- Native-speaker review of Malayalam and Hindi terminology and variants.
- Browser automation, assistive-technology checks and translated UI copy.
- Isolated document workers with hard resource/time budgets.
- More extraction fixtures for real-world PDF layouts, with permission to share.
- Review registry ownership, trusted publishing and initial tagged release.

Acceptance: reproducible failures fixed with tests, audited dependencies, manual
accessibility review, and clear publication instructions. Gather feedback through
repository issues without collecting student documents by default.

## v0.2 — evaluate before adding intelligence

- Educator-labeled datasets across subjects/languages, with explicit consent,
  licensing, held-out evaluation, and annotation guidance.
- Optional semantic matching behind a clearly named mode with offline behavior,
  model/data licensing, explainable results and measured error rates.
- Separate “mentioned,” “explained,” and “assessed” evidence categories only after
  evaluation shows they can be distinguished reliably.
- Reference catalog provenance, section-level mappings and reviewed contributions.

Acceptance: publish methodology, per-language error analysis and limitations.
Do not optimize synthetic fixture pass rates as a substitute for evaluation.

## Community adoption plan

1. Publish an honest tagged release and short worked examples after review.
2. Invite students and educators to test with public/sample materials.
3. Label approachable documentation, terminology and extraction issues.
4. Provide a small contributor walkthrough and transparent review decisions.
5. Review feedback periodically; publish aggregate metrics only when collected,
   verifiable, meaningful and privacy-preserving.
6. Define co-maintainer responsibilities and governance if participation grows.

Hosted multi-user accounts, LMS integrations and automatic OCR are uncommitted
future possibilities requiring security/privacy design and demonstrated demand.

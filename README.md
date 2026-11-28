# SyllabusGuard

**Know what’s covered. Find what’s next.**

SyllabusGuard is an offline, explainable framework for comparing study material
against explicit syllabus topics. Version **0.1.0** provides a Python engine,
local web application, REST API, CLI, JavaScript SDK, and reusable GitHub Action.

It detects **textual coverage gaps**, not student ability. A topic mention can be
wrong, negated, superficial, or copied: SyllabusGuard cannot establish factual
accuracy, teaching quality, exam readiness, or mastery.

## Quick start

Python 3.10+ is required. Install from this repository; publication to PyPI is a
separate maintainer step.

```bash
git clone https://github.com/statusmp4business-pixel/syllabusguard.git
cd syllabusguard
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install -e '.[web]'
syllabusguard serve
```

Open **http://127.0.0.1:8000**. Paste one topic per line and your notes, or upload
syllabus and material files. Try the built-in example and download a JSON report.
The interface adapts to narrow screens and uses labeled controls, keyboard focus
indicators, live status updates, and text status labels.

Analysis runs on the machine hosting the application. It makes no external model,
translation, or reference-service requests. The application does not persist
uploads; the HTTP framework may temporarily spool multipart files to disk.
Reference links open external OpenStax pages only when you choose them.

## What works

| Feature | v0.1.0 behavior |
| --- | --- |
| Syllabus coverage | Weighted percentage of topics with an exact normalized phrase or alias |
| Missing topics | Topics without at least 50% non-stopword overlap in a text window |
| Partial evidence | At least 50% token overlap, without a contiguous exact phrase |
| Knowledge gaps | Missing/partial topics and topics with explicitly declared, uncovered prerequisites |
| Multilingual matching | Unicode-aware English, Malayalam, Hindi text; 12 cross-language glossary concepts; custom aliases |
| Academic reference matching | Five bundled OpenStax book records, matched by topic/alias to catalog subjects |
| Documents | Text-based PDF, DOCX paragraphs/tables, UTF-8 Markdown and TXT |
| Integrations | Python, JSON/multipart REST, fetch-based JS SDK, CLI, Linux GitHub Action |

The glossary covers photosynthesis, cell division, respiration, ecosystems,
gravity, Newton’s laws, energy, chemical bonding, atomic structure,
differentiation, integration, and probability. Arbitrary text in the three
languages supports exact matching. Cross-language matches outside the glossary
require explicit aliases. The UI itself is in English.

## CLI

```bash
syllabusguard analyze \
  --syllabus examples/syllabus.json \
  --material examples/notes.md \
  --fail-under 75 \
  --output report.json
```

The example returns **75% weighted coverage**: cell division is missing, while
photosynthesis and cellular respiration are mentioned. Respiration also reports
its uncovered cell-division prerequisite.

Exit status: **0** success/threshold met; **1** coverage below threshold; **2**
invalid input or I/O error. Without `--output`, JSON goes to stdout.
`python -m syllabusguard` also works.

## Syllabus format

JSON supports stable IDs, weights, aliases, and a prerequisite DAG:

```json
{
  "title": "Biology foundations",
  "topics": [
    {"id": "cells", "title": "Cell division", "weight": 1},
    {
      "id": "photosynthesis",
      "title": "Photosynthesis",
      "aliases": ["പ്രകാശസംശ്ലേഷണം", "प्रकाश संश्लेषण"],
      "weight": 2,
      "prerequisites": ["cells"]
    }
  ]
}
```

For PDF, DOCX, Markdown or TXT syllabi, **each nonblank extracted line is a
topic**, including headings. Common list/Markdown prefixes are stripped. This is
not an automatic curriculum outline extractor; use JSON for reliable structure.
See [format limits](docs/architecture.md#input-contract).

## Python

```python
from syllabusguard import AnalysisRequest, Syllabus, Topic, analyze

report = analyze(
    AnalysisRequest(
        syllabus=Syllabus(topics=[Topic(id="p", title="Photosynthesis")]),
        material="प्रकाश संश्लेषण",
    )
)
assert report.coverage_percent == 100
print(report.model_dump_json(indent=2))
```

## REST API and JavaScript

```bash
curl http://127.0.0.1:8000/api/v1/analyze \
  -H 'Content-Type: application/json' \
  -d '{"syllabus":{"topics":[{"id":"p","title":"Photosynthesis"}]},"material":"Photosynthesis uses light."}'
```

```javascript
import { SyllabusGuard } from "./sdk/index.js";

const client = new SyllabusGuard("http://127.0.0.1:8000");
const report = await client.analyze(
  { topics: [{ id: "p", title: "Photosynthesis" }] },
  "പ്രകാശസംശ്ലേഷണം"
);
console.log(report.coverage_percent);
```

See [API documentation](docs/api.md) and [SDK usage](sdk/README.md).
The API serves its schema at `/openapi.json`. Same-origin requests work out of
the box; cross-origin browser access requires your reverse proxy's explicit CORS
configuration.

## GitHub Action

After this implementation is merged, reference a reviewed commit SHA in your
workflow. A version tag may be used once the maintainer creates it.

```yaml
permissions:
  contents: read
steps:
  - uses: actions/checkout@v4
  - uses: statusmp4business-pixel/syllabusguard@main
    with:
      syllabus: curriculum/syllabus.json
      material: notes/chapter.md
      fail-under: '80'
      report: syllabusguard-report.json
```

The action uses Bash and is supported on Linux runners. It installs the Python
package from the selected action checkout into an isolated runner environment.
User inputs are passed as quoted environment variables, not interpolated shell
code. Thresholds only measure phrase coverage.

## Development and validation

```bash
python -m pip install -e '.[dev]'
ruff check .
pytest --cov-fail-under=85
python benchmarks/evaluate.py
node --test sdk/test.js
python -m build
python -m twine check dist/*
pip-audit --local --skip-editable
```

Node 20+ runs the SDK tests. To include real HTTP integration, start the server
and set `SYLLABUSGUARD_TEST_URL=http://127.0.0.1:8000` when running them.
CI tests Python 3.10–3.13, the SDK with a running API, the reusable Action, package
builds, and dependency auditing. See [verification record](docs/validation.md)
for checks actually performed during implementation.

The [benchmark](benchmarks/README.md) is a small synthetic regression dataset,
not evidence of real-world educational accuracy. It includes known failures of
lexical matching. No adoption, download, or contributor metrics are claimed.

## Limits and safe deployment

- No LLM, embeddings, OCR, stemming, automatic translation, or semantic reasoning.
- No factual verification, plagiarism detection, citation existence checking, or
  inference about student mastery. References are suggested reading.
- A normalized exact phrase is enough for “covered,” even in a negated sentence.
  Reordered or coincidental word overlap can produce “partial.”
- Phrase matching uses overlapping sentence windows of at most 600 characters.
  Sentence boundaries, unusual PDF extraction, complex scripts and inflections
  can cause missed matches.
- Scanned/encrypted PDFs, images, DOCX headers/footers/text boxes, and complex
  layout reconstruction are not supported.
- Local-first API: no built-in authentication, rate limiting, storage, or user
  accounts. Do not expose untrusted document parsing publicly without an
  authenticated gateway and CPU/memory/time/process isolation. File-size checks
  do not make document parsers safe against every decompression/resource attack.

See [security policy](SECURITY.md), [architecture](docs/architecture.md),
[development guide](docs/development.md), and [roadmap](docs/roadmap.md).

## Contributing and license

Contributions to tests, terminology, accessibility, extraction, and documentation
are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Code and original fixtures are licensed
under [Apache 2.0](LICENSE). Catalog metadata links to external works; their
content is not bundled and retains its own licensing.

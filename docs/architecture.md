# Architecture and matching contract

The Python package owns the analysis rules. The CLI and FastAPI application
validate inputs with the same Pydantic models, extract documents, and call
`analyze(AnalysisRequest)`. The browser and JavaScript SDK call that HTTP API.

```text
JSON / PDF / DOCX / MD / TXT
           |
  bounded document extraction
           |
   Syllabus + material validation
           |
  normalization -> aliases -> evidence windows
           |
  weighted coverage + prerequisite gaps + reference suggestions
           |
        JSON report
```

## Input contract

- 1–100 topics; unique ASCII IDs of 1–64 letters, digits, underscores or hyphens.
- Titles and aliases: 1–200 characters after trimming; at most 20 custom aliases.
- Weight: finite number greater than 0 and at most 100; default 1.
- At most 30 prerequisites per topic. Unknown IDs and cyclic graphs are rejected.
- Material: 1–200,000 characters, not whitespace-only.
- Files: at most 5 MiB each; HTTP request body at most 11 MiB, checked on the
  actual received stream even if Content-Length is absent or false.
- PDF: valid signature, no encryption, at most 100 pages; expanded page content
  checked at 20 MiB after decompression. Scanned PDFs need external OCR.
- DOCX: at most 2,000 ZIP members and 20 MiB declared expanded content; no
  encrypted members. Only main paragraphs and tables are extracted.
- Plain text must be UTF-8 (optional BOM). Unknown extensions are rejected.

JSON syllabus limits also apply to extracted topic lines. No disk paths or URLs
are accepted by the REST analysis endpoints. The CLI reads only explicitly
supplied local paths. The multipart framework can spool temporary files; uploads
are closed after processing.

## Algorithm

1. NFKC-normalize and casefold strings. Keep Unicode letters, marks and numbers;
   convert punctuation and other characters to spaces and collapse whitespace.
   Combining marks are retained for Malayalam and Devanagari.
2. Expand a topic's title/custom aliases through the bundled glossary when an
   alias exactly equals a glossary entry after normalization.
3. Split material at newlines and sentence punctuation. Divide long segments
   into 600-character windows with a 400-character stride (200 overlap).
4. A whole normalized phrase, bounded by spaces, yields **covered**. Otherwise
   calculate the fraction of the alias's unique non-stopword tokens present in
   a window. A best fraction of at least 0.5 yields **partial**; below that is
   **missing**. Tokens can be out of order. Exact matches override earlier
   partial matches; the earliest exact evidence is returned. Ties retain the
   earlier candidate.
5. Weighted coverage = 100 × sum(weights of covered topics) / sum(all weights),
   rounded to two decimals. Partial topics contribute zero.
6. Report direct prerequisites that are not covered. `knowledge_gaps` includes
   every partial/missing topic plus any topic with an unmet direct prerequisite.
   Prerequisite coverage refers to material evidence, not learner proficiency.
7. Suggest catalog records whose subject exactly matches an expanded topic
   alias. No network request, claim validation, or retrieval of book text occurs.

Each result has a stable ID, status, at most one evidence excerpt (up to 600
characters), token-overlap score, matched alias for exact evidence, references,
and unmet prerequisite IDs. Scores are neither calibrated confidence nor grades.

Runtime scales with topics × aliases × windows. This bounded implementation
targets individual notes and small curricula; it is not a bulk search engine.
All matching is deterministic for the same package version and input.

## Extending

Add translations to `data/concepts.json` with tests and a linguistic source or
review explanation. Add reference records with a stable ID, accurate book title,
publisher, HTTPS URL, and subjects matching glossary keys. Changing aliases can
change coverage; benchmark and document those changes. A custom syllabus can
supply aliases without modifying the package.

The global catalog is cached internally; analysis returns deep copies to prevent
callers from mutating later reports. The core never executes uploaded content,
calls subprocesses, extracts ZIP members to disk, or follows supplied links.

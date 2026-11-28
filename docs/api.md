# HTTP API v1

Start with `syllabusguard serve`. Default bind: `127.0.0.1:8000`.
The full generated JSON Schema is available from `GET /openapi.json`.
Interactive Swagger/Redoc pages are disabled to avoid external script resources.

| Endpoint | Request | Response |
| --- | --- | --- |
| `GET /health` | None | Status and package version |
| `POST /api/v1/analyze` | JSON: `syllabus`, `material` | Coverage report |
| `POST /api/v1/analyze/files` | Multipart: `syllabus`, `material` files | Same coverage report |
| `GET /` | None | Bundled web application |

## JSON example

```json
{
  "syllabus": {
    "title": "Plants",
    "topics": [{"id": "p", "title": "Photosynthesis", "weight": 1}]
  },
  "material": "प्रकाश संश्लेषण"
}
```

The report includes `version`, `syllabus_title`, `coverage_percent`, `topics`,
`missing_topics`, `knowledge_gaps`, and `limitations`.
Each topic includes `id`, `title`, `status` (covered/partial/missing),
`evidence` (or null), `references`, and `unmet_prerequisites`.
Evidence contains `excerpt`, `matched_alias` (null for partial evidence), and
`token_overlap`. References contain `id`, `title`, `publisher`, `url`, `topics`.

## Files

```bash
curl http://127.0.0.1:8000/api/v1/analyze/files \
  -F syllabus=@examples/syllabus.json \
  -F material=@examples/notes.md
```

A syllabus can be JSON or a supported document with one topic per line. Material
can be PDF, DOCX, MD, MARKDOWN, or TXT. Extensions are case-insensitive. Both
fields are required. There is no endpoint for loading arbitrary server paths or
remote URLs.

## Errors

- **422**: invalid schema, unsupported/empty/corrupt documents, text/page/expanded
  size limits, encrypted PDF, or no extractable text.
- **413**: HTTP body exceeds 11 MiB, or a multipart file exceeds 5 MiB.
- **404**: unknown route.

Errors expose a short `detail` string, without echoing the input or raw parser
tracebacks. The CLI gives more detailed local validation messages.

## Operations

There is no database, telemetry, authentication, quota system, or background
worker. JSON analysis runs in FastAPI's thread pool; file processing is also
offloaded from the async event loop. Request bodies are bounded but buffered
before parsing; account for this memory per concurrent request.

Responses set no-store, nosniff, frame-denial and a same-origin content-security
policy. CORS is not enabled. For public use, configure TLS, authentication, request
and concurrency limits, timeouts, and isolated document workers externally.
Process-level memory/CPU limits are still necessary for hostile PDFs: inspection
of expanded content happens after decompression. Never describe this API as
hardened multi-tenant hosting.

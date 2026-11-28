"""Local-first HTTP API. Put authentication and resource isolation in front of public use."""

from importlib.resources import files
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from .documents import MAX_FILE_BYTES, DocumentError, extract_text, syllabus_from_text
from .engine import analyze
from .models import AnalysisRequest, Report, Syllabus

MAX_REQUEST_BYTES = 11 * 1024 * 1024


class RequestGuard:
    """Enforce actual stream size, including requests without Content-Length.

    Buffer within a bounded budget before multipart parsing; never trust the header alone.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        async def secure_send(message):
            if message["type"] == "http.response.start":
                message.setdefault("headers", []).extend(
                    [
                        (b"x-content-type-options", b"nosniff"),
                        (b"x-frame-options", b"DENY"),
                        (b"cache-control", b"no-store"),
                        (
                            b"content-security-policy",
                            b"default-src 'self'; script-src 'self'; style-src 'self'; "
                            b"img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; "
                            b"base-uri 'none'; form-action 'self'",
                        ),
                    ]
                )
            await send(message)

        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            body.extend(message.get("body", b""))
            if len(body) > MAX_REQUEST_BYTES:
                return await JSONResponse({"detail": "Request exceeds 11 MiB"}, status_code=413)(
                    scope, receive, secure_send
                )
            if not message.get("more_body", False):
                break
        delivered = False

        async def replay():
            nonlocal delivered
            if not delivered:
                delivered = True
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        await self.app(scope, replay, secure_send)


app = FastAPI(title="SyllabusGuard", version="0.1.0", docs_url=None, redoc_url=None)
app.add_middleware(RequestGuard)


@app.exception_handler(RequestValidationError)
async def invalid_request(request, exc):
    # Avoid echoing submitted educational material or parser internals.
    return JSONResponse(status_code=422, content={"detail": "Invalid request; see /openapi.json"})


@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.0"}


@app.post("/api/v1/analyze", response_model=Report)
def analyze_json(request: AnalysisRequest):
    return analyze(request)


def analyze_documents(syllabus_data, syllabus_name, material_data, material_name):
    if syllabus_name.lower().endswith(".json"):
        syllabus = Syllabus.model_validate_json(syllabus_data)
    else:
        syllabus = syllabus_from_text(extract_text(syllabus_data, syllabus_name))
    material = extract_text(material_data, material_name)
    return analyze(AnalysisRequest(syllabus=syllabus, material=material))


@app.post("/api/v1/analyze/files", response_model=Report)
async def analyze_files(
    syllabus: Annotated[UploadFile, File()], material: Annotated[UploadFile, File()]
):
    try:
        syllabus_data = await syllabus.read(MAX_FILE_BYTES + 1)
        material_data = await material.read(MAX_FILE_BYTES + 1)
        if len(syllabus_data) > MAX_FILE_BYTES or len(material_data) > MAX_FILE_BYTES:
            raise HTTPException(413, "Each file must be at most 5 MiB")
        return await run_in_threadpool(
            analyze_documents,
            syllabus_data,
            syllabus.filename or "",
            material_data,
            material.filename or "",
        )
    except (DocumentError, ValidationError):
        raise HTTPException(
            422, "Cannot analyze files; check formats, limits and syllabus schema"
        ) from None
    finally:
        await syllabus.close()
        await material.close()


WEB = files("syllabusguard").joinpath("web")
app.mount("/assets", StaticFiles(directory=str(WEB)), name="assets")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(str(WEB.joinpath("index.html")))

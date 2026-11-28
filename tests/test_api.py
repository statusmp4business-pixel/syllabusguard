import asyncio
import json

import pytest
from fastapi.testclient import TestClient
from test_documents import make_docx, make_pdf

from syllabusguard.api import MAX_REQUEST_BYTES, app

client = TestClient(app)
SYLLABUS = {"topics": [{"id": "p", "title": "Photosynthesis"}]}


def test_health_assets_schema_and_headers():
    assert client.get("/health").json()["version"] == "0.1.0"
    for path in ["/", "/assets/app.js", "/assets/style.css", "/openapi.json"]:
        response = client.get(path)
        assert response.status_code == 200
        assert response.headers["x-content-type-options"] == "nosniff"
        assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert client.get("/assets/../../pyproject.toml").status_code == 404


def test_json_endpoint():
    response = client.post(
        "/api/v1/analyze", json={"syllabus": SYLLABUS, "material": "പ്രകാശസംശ്ലേഷണം"}
    )
    assert response.status_code == 200
    assert response.json()["coverage_percent"] == 100


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"syllabus": SYLLABUS, "material": " "},
        {"syllabus": SYLLABUS, "material": "secret text", "unexpected": True},
    ],
)
def test_validation_does_not_echo_input(payload):
    response = client.post("/api/v1/analyze", json=payload)
    assert response.status_code == 422
    assert "secret text" not in response.text


@pytest.mark.parametrize(
    ("filename", "data", "expected"),
    [
        ("notes.txt", b"Photosynthesis", 100),
        ("notes.md", b"# Photosynthesis", 100),
        ("notes.pdf", make_pdf(), 100),
        ("notes.docx", make_docx(), 100),
    ],
)
def test_upload_formats(filename, data, expected):
    response = client.post(
        "/api/v1/analyze/files",
        files={
            "syllabus": ("syllabus.json", json.dumps(SYLLABUS)),
            "material": (filename, data),
        },
    )
    assert response.status_code == 200, response.text
    assert response.json()["coverage_percent"] == expected


def test_plain_syllabus_upload():
    response = client.post(
        "/api/v1/analyze/files",
        files={
            "syllabus": ("topics.md", b"- Photosynthesis"),
            "material": ("notes.txt", b"Photosynthesis"),
        },
    )
    assert response.status_code == 200
    assert response.json()["coverage_percent"] == 100


@pytest.mark.parametrize("syllabus", [b"{", b"{}", b'{"topics":[]}'])
def test_bad_syllabus_json(syllabus):
    response = client.post(
        "/api/v1/analyze/files",
        files={"syllabus": ("topics.json", syllabus), "material": ("notes.txt", b"notes")},
    )
    assert response.status_code == 422


def test_bad_upload_and_size_limits():
    response = client.post(
        "/api/v1/analyze/files",
        files={
            "syllabus": ("topics.json", json.dumps(SYLLABUS)),
            "material": ("notes.pdf", b"invalid"),
        },
    )
    assert response.status_code == 422
    response = client.post(
        "/api/v1/analyze/files",
        files={
            "syllabus": ("topics.json", json.dumps(SYLLABUS)),
            "material": ("notes.txt", b"x" * (5 * 1024 * 1024 + 1)),
        },
    )
    assert response.status_code == 413
    assert client.post("/api/v1/analyze", content=b"x" * (MAX_REQUEST_BYTES + 1)).status_code == 413


def test_body_limit_without_content_length():
    async def exercise():
        sent = []

        async def receive():
            return {
                "type": "http.request",
                "body": b"x" * (MAX_REQUEST_BYTES + 1),
                "more_body": False,
            }

        async def send(message):
            sent.append(message)

        await app(
            {
                "type": "http",
                "method": "POST",
                "path": "/api/v1/analyze",
                "headers": [],
                "query_string": b"",
                "scheme": "http",
                "server": ("test", 80),
                "client": ("test", 123),
                "root_path": "",
                "http_version": "1.1",
            },
            receive,
            send,
        )
        assert sent[0]["status"] == 413

    asyncio.run(exercise())

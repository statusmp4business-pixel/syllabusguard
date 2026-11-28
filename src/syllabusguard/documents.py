"""Bounded document extraction, without writes or external requests."""

import io
import re
import zipfile
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from .models import Syllabus, Topic

MAX_FILE_BYTES = 5 * 1024 * 1024
MAX_TEXT_CHARS = 200_000
MAX_EXPANDED_BYTES = 20 * 1024 * 1024


class DocumentError(ValueError):
    """Invalid, unsupported, empty or oversized input."""


def extract_text(data: bytes, filename: str) -> str:
    if not data or len(data) > MAX_FILE_BYTES:
        raise DocumentError("Documents must contain 1 byte to 5 MiB")
    suffix = Path(filename).suffix.lower()
    try:
        if suffix in {".txt", ".md", ".markdown"}:
            text = data.decode("utf-8-sig")
        elif suffix == ".pdf":
            if not data.startswith(b"%PDF-"):
                raise DocumentError("Invalid PDF signature")
            reader = PdfReader(io.BytesIO(data), strict=True)
            if reader.is_encrypted:
                raise DocumentError("Encrypted PDFs are not supported")
            if len(reader.pages) > 100:
                raise DocumentError("PDF documents are limited to 100 pages")
            parts = []
            for page in reader.pages:
                content = page.get_contents()
                if content is not None and len(content.get_data()) > MAX_EXPANDED_BYTES:
                    raise DocumentError("PDF page content exceeds 20 MiB")
                parts.append(page.extract_text() or "")
                if sum(map(len, parts)) > MAX_TEXT_CHARS:
                    raise DocumentError("Extracted text exceeds 200,000 characters")
            text = "\n".join(parts)
        elif suffix == ".docx":
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                entries = archive.infolist()
                if (
                    len(entries) > 2000
                    or sum(item.file_size for item in entries) > MAX_EXPANDED_BYTES
                ):
                    raise DocumentError("DOCX expanded size exceeds supported limits")
                if any(item.flag_bits & 1 for item in entries):
                    raise DocumentError("Encrypted DOCX files are not supported")
            document = Document(io.BytesIO(data))
            parts = [paragraph.text for paragraph in document.paragraphs]
            parts.extend(
                cell.text for table in document.tables for row in table.rows for cell in row.cells
            )
            text = "\n".join(parts)
        else:
            raise DocumentError("Supported extensions: .pdf, .docx, .md, .markdown, .txt")
    except DocumentError:
        raise
    except Exception as exc:
        raise DocumentError("Cannot read document; check its format and encoding") from exc
    if not text.strip():
        raise DocumentError("No readable text found; scanned PDFs require external OCR")
    if len(text) > MAX_TEXT_CHARS:
        raise DocumentError("Extracted text exceeds 200,000 characters")
    return text


def read_document(path: Path) -> str:
    with path.open("rb") as stream:
        return extract_text(stream.read(MAX_FILE_BYTES + 1), path.name)


def syllabus_from_text(text: str) -> Syllabus:
    """Every nonblank line is a topic; strip common Markdown/list prefixes."""
    titles = [
        re.sub(r"^\s*(?:#{1,6}\s+|[-*+]\s+|\d+[.)]\s+)", "", line).strip()
        for line in text.splitlines()
        if line.strip()
    ]
    return Syllabus(
        topics=[
            Topic(id=f"topic-{index}", title=title) for index, title in enumerate(titles, start=1)
        ]
    )

import io
import zipfile

import pytest
from docx import Document
from pypdf import PdfWriter
from reportlab.pdfgen.canvas import Canvas

from syllabusguard.documents import (
    MAX_EXPANDED_BYTES,
    MAX_FILE_BYTES,
    DocumentError,
    extract_text,
    read_document,
    syllabus_from_text,
)


def make_pdf(text="Photosynthesis converts light into chemical energy"):
    stream = io.BytesIO()
    canvas = Canvas(stream)
    canvas.drawString(40, 700, text)
    canvas.save()
    return stream.getvalue()


def make_docx():
    stream = io.BytesIO()
    document = Document()
    document.add_paragraph("प्रकाश संश्लेषण")
    document.add_table(rows=1, cols=1).cell(0, 0).text = "കോശവിഭജനം"
    document.save(stream)
    return stream.getvalue()


@pytest.mark.parametrize("suffix", [".txt", ".md", ".markdown", ".TXT"])
def test_utf8_text(suffix):
    assert extract_text("प्रकाश संश्लेषण".encode("utf-8-sig"), "notes" + suffix) == "प्रकाश संश्लेषण"


def test_pdf_docx_and_tables():
    assert "Photosynthesis" in extract_text(make_pdf(), "notes.pdf")
    text = extract_text(make_docx(), "notes.docx")
    assert "प्रकाश संश्लेषण" in text
    assert "കോശവിഭജനം" in text


def test_read_and_syllabus_lines(tmp_path):
    path = tmp_path / "notes.md"
    path.write_text("# Photosynthesis\n- Cell division\n\n1. Gravity", encoding="utf-8")
    syllabus = syllabus_from_text(read_document(path))
    assert [topic.title for topic in syllabus.topics] == [
        "Photosynthesis",
        "Cell division",
        "Gravity",
    ]


@pytest.mark.parametrize(
    ("data", "filename"),
    [
        (b"", "empty.txt"),
        (b"\xff", "bad.txt"),
        (b"   ", "blank.md"),
        (b"x", "bad.pdf"),
        (b"%PDF-1.7 broken", "bad.pdf"),
        (b"not a zip", "bad.docx"),
        (b"text", "bad.html"),
        (b"x" * (MAX_FILE_BYTES + 1), "large.txt"),
        (b"x" * 200001, "long.md"),
    ],
)
def test_invalid_documents(data, filename):
    with pytest.raises(DocumentError):
        extract_text(data, filename)


def test_encrypted_and_scanned_pdfs():
    for encrypted in [False, True]:
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        if encrypted:
            writer.encrypt("secret")
        data = io.BytesIO()
        writer.write(data)
        with pytest.raises(DocumentError, match="Encrypted|No readable"):
            extract_text(data.getvalue(), "notes.pdf")


def test_page_limit():
    writer = PdfWriter()
    for _ in range(101):
        writer.add_blank_page(width=100, height=100)
    stream = io.BytesIO()
    writer.write(stream)
    with pytest.raises(DocumentError, match="100 pages"):
        extract_text(stream.getvalue(), "notes.pdf")


def test_zip_bomb_size_guard():
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", b"x" * (MAX_EXPANDED_BYTES + 1))
    with pytest.raises(DocumentError, match="expanded size"):
        extract_text(stream.getvalue(), "notes.docx")

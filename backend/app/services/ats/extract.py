"""Extracts plain text and structural signals from an uploaded résumé file.

These signals (images, tables, multi-column layout, page count) are what
most rule-based checks in rules.py key off of, since they are the things
that commonly break ATS text extraction regardless of the actual wording.
"""
from dataclasses import dataclass
from io import BytesIO

import docx
import pdfplumber


@dataclass
class ExtractedDocument:
    text: str
    page_count: int
    has_images: bool
    has_tables: bool
    likely_multi_column: bool


def _page_is_multi_column(page: "pdfplumber.page.Page") -> bool:
    words = page.extract_words()
    if len(words) < 20:
        return False

    # Group words into text rows (lines). For each row, find its single
    # widest horizontal gap between adjacent words. A genuine two-column
    # layout has a wide gap (much wider than a normal inter-word space) at
    # roughly the *same* x position on almost every row -- a persistent
    # vertical gutter. A single wrapped paragraph or a short right-aligned
    # date next to a role/company only produces a handful of such gaps, and
    # rarely at a consistent position, so it stays well under the threshold.
    rows: dict[int, list] = {}
    for w in words:
        row_key = round(w["top"] / 3)
        rows.setdefault(row_key, []).append(w)
    if len(rows) < 8:
        return False

    min_gap = page.width * 0.04
    gap_centers = []
    for row_words in rows.values():
        row_words = sorted(row_words, key=lambda w: w["x0"])
        if len(row_words) < 2:
            continue
        best_gap, best_center = 0.0, None
        for a, b in zip(row_words, row_words[1:]):
            gap = b["x0"] - a["x1"]
            if gap > best_gap:
                best_gap, best_center = gap, (a["x1"] + b["x0"]) / 2
        if best_gap >= min_gap:
            gap_centers.append(best_center)

    if len(gap_centers) < len(rows) * 0.5:
        return False

    gap_centers.sort()
    median = gap_centers[len(gap_centers) // 2]
    aligned = sum(1 for c in gap_centers if abs(c - median) < page.width * 0.08)
    return aligned >= len(rows) * 0.5


def extract_from_pdf(file_bytes: bytes) -> ExtractedDocument:
    text_parts: list[str] = []
    has_images = False
    has_tables = False
    multi_column = False

    with pdfplumber.open(BytesIO(file_bytes)) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            text_parts.append(page.extract_text() or "")
            if page.images:
                has_images = True
            if page.find_tables():
                has_tables = True
            if _page_is_multi_column(page):
                multi_column = True

    return ExtractedDocument(
        text="\n".join(text_parts),
        page_count=page_count,
        has_images=has_images,
        has_tables=has_tables,
        likely_multi_column=multi_column,
    )


def extract_from_docx(file_bytes: bytes) -> ExtractedDocument:
    document = docx.Document(BytesIO(file_bytes))
    text = "\n".join(p.text for p in document.paragraphs)

    has_images = len(document.inline_shapes) > 0
    has_tables = len(document.tables) > 0

    # docx doesn't paginate; estimate using a rough words-per-page heuristic.
    word_count = len(text.split())
    page_count = max(1, round(word_count / 500))

    return ExtractedDocument(
        text=text,
        page_count=page_count,
        has_images=has_images,
        has_tables=has_tables,
        likely_multi_column=False,
    )


SUPPORTED_CONTENT_TYPES = {
    "application/pdf": extract_from_pdf,
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": extract_from_docx,
}


def extract_document(filename: str, content_type: str, file_bytes: bytes) -> ExtractedDocument:
    lower_name = filename.lower()
    if content_type in SUPPORTED_CONTENT_TYPES:
        return SUPPORTED_CONTENT_TYPES[content_type](file_bytes)
    if lower_name.endswith(".pdf"):
        return extract_from_pdf(file_bytes)
    if lower_name.endswith(".docx"):
        return extract_from_docx(file_bytes)
    raise ValueError("Unsupported file type. Please upload a PDF or DOCX file.")

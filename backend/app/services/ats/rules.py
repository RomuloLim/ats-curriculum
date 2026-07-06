"""Heuristic ATS-friendliness checks, run against extracted résumé text."""
import re
from dataclasses import dataclass
from typing import Callable

from app.services.ats.extract import ExtractedDocument

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{7,}\d)")
BULLET_LINE_RE = re.compile(r"^\s*[•\-\*▪●○]\s+", re.MULTILINE)
GARBLED_RE = re.compile(r"[-]")
METRIC_RE = re.compile(r"\d")

SECTION_KEYWORDS = {
    "experience": ["experience", "experiência", "employment", "work history"],
    "education": ["education", "formação", "academic"],
    "skills": ["skills", "habilidades", "competências", "technical skills"],
    "summary": ["summary", "resumo", "profile", "objective", "perfil"],
}


@dataclass
class CheckResult:
    id: str
    name: str
    severity: str  # "pass" | "warning" | "fail"
    message: str
    weight: int = 1


CheckFn = Callable[[ExtractedDocument], CheckResult]


def check_parseable_text(doc: ExtractedDocument) -> CheckResult:
    word_count = len(doc.text.split())
    if word_count < 50:
        return CheckResult(
            "parseable_text",
            "Extractable text",
            "fail",
            "Almost no text could be extracted. The file is likely image-based "
            "(a scan or a design exported as an image), which most ATS cannot read at all.",
            weight=3,
        )
    return CheckResult(
        "parseable_text",
        "Extractable text",
        "pass",
        f"Extracted {word_count} words of selectable text.",
        weight=3,
    )


def check_contact_info(doc: ExtractedDocument) -> CheckResult:
    has_email = bool(EMAIL_RE.search(doc.text))
    has_phone = bool(PHONE_RE.search(doc.text))
    if has_email and has_phone:
        return CheckResult("contact_info", "Contact information", "pass", "Email and phone number were both found.")
    if has_email or has_phone:
        missing = "phone number" if has_email else "email address"
        return CheckResult(
            "contact_info", "Contact information", "warning", f"Could not find a {missing} in the document text."
        )
    return CheckResult(
        "contact_info", "Contact information", "fail", "No email address or phone number could be found in the text."
    )


def check_section_headings(doc: ExtractedDocument) -> CheckResult:
    lower_text = doc.text.lower()
    found = [section for section, kws in SECTION_KEYWORDS.items() if any(kw in lower_text for kw in kws)]
    missing = [s for s in SECTION_KEYWORDS if s not in found]
    if len(found) == len(SECTION_KEYWORDS):
        return CheckResult(
            "section_headings", "Standard section headings", "pass",
            "Found Summary, Skills, Experience and Education sections.", weight=2,
        )
    if len(found) >= 2:
        return CheckResult(
            "section_headings", "Standard section headings", "warning",
            f"Missing recognizable heading(s) for: {', '.join(missing)}. "
            "Use plain, standard headings so ATS parsers can map content correctly.",
            weight=2,
        )
    return CheckResult(
        "section_headings", "Standard section headings", "fail",
        "Could not detect standard section headings (Summary/Skills/Experience/Education).", weight=2,
    )


def check_images(doc: ExtractedDocument) -> CheckResult:
    if doc.has_images:
        return CheckResult(
            "images", "Images / photo / icons", "warning",
            "The document contains embedded images or icons. Many ATS ignore or mis-handle "
            "image content (including profile photos) — prefer plain text.",
        )
    return CheckResult("images", "Images / photo / icons", "pass", "No embedded images detected.")


def check_tables(doc: ExtractedDocument) -> CheckResult:
    if doc.has_tables:
        return CheckResult(
            "tables", "Layout tables", "warning",
            "Tables were detected. Tables can scramble the reading order when parsed by an ATS.",
        )
    return CheckResult("tables", "Layout tables", "pass", "No tables detected.")


def check_multi_column(doc: ExtractedDocument) -> CheckResult:
    if doc.likely_multi_column:
        return CheckResult(
            "layout_columns", "Single-column layout", "warning",
            "The layout looks like it may use multiple columns. Many ATS read left-to-right, "
            "top-to-bottom and will interleave multi-column text incorrectly.",
        )
    return CheckResult("layout_columns", "Single-column layout", "pass", "Layout looks single-column.")


def check_length(doc: ExtractedDocument) -> CheckResult:
    word_count = len(doc.text.split())
    if word_count == 0:
        return CheckResult("length", "Resume length", "fail", "No text to measure length.")
    if doc.page_count > 3:
        return CheckResult(
            "length", "Resume length", "warning",
            f"The document is {doc.page_count} pages long. 1-2 pages is generally recommended.",
        )
    if word_count < 150:
        return CheckResult(
            "length", "Resume length", "warning",
            "The resume looks very short — make sure experience and skills are described in enough detail.",
        )
    return CheckResult("length", "Resume length", "pass", f"Length looks reasonable ({doc.page_count} page(s)).")


def check_bullets(doc: ExtractedDocument) -> CheckResult:
    bullet_lines = len(BULLET_LINE_RE.findall(doc.text))
    if bullet_lines == 0:
        return CheckResult(
            "bullets", "Bullet points", "warning",
            "No bullet points were detected. Bulleted achievements are easier for both ATS and "
            "recruiters to scan than paragraphs.",
        )
    return CheckResult("bullets", "Bullet points", "pass", f"Found {bullet_lines} bullet point(s).")


def check_quantified_achievements(doc: ExtractedDocument) -> CheckResult:
    bullet_lines = BULLET_LINE_RE.split(doc.text)
    lines_with_numbers = sum(1 for line in bullet_lines if METRIC_RE.search(line))
    if len(bullet_lines) <= 1:
        return CheckResult(
            "quantified_achievements", "Quantifiable achievements", "warning",
            "Couldn't evaluate — no bullet points to check for metrics.",
        )
    ratio = lines_with_numbers / max(1, len(bullet_lines) - 1)
    if ratio < 0.15:
        return CheckResult(
            "quantified_achievements", "Quantifiable achievements", "warning",
            "Few bullet points include numbers or metrics. Quantifying impact (%, time saved, "
            "team size, etc.) makes achievements more concrete.",
        )
    return CheckResult(
        "quantified_achievements", "Quantifiable achievements", "pass",
        "A good share of bullet points include numbers or metrics.",
    )


def check_garbled_characters(doc: ExtractedDocument) -> CheckResult:
    if GARBLED_RE.search(doc.text):
        return CheckResult(
            "encoding", "Text encoding", "fail",
            "Found characters from private-use Unicode ranges (often leftover from icon fonts). "
            "These usually render as garbage or missing glyphs when parsed by an ATS.",
            weight=2,
        )
    return CheckResult("encoding", "Text encoding", "pass", "No obviously broken characters found.", weight=2)


ALL_CHECKS: list[CheckFn] = [
    check_parseable_text,
    check_contact_info,
    check_section_headings,
    check_images,
    check_tables,
    check_multi_column,
    check_length,
    check_bullets,
    check_quantified_achievements,
    check_garbled_characters,
]


def run_checks(doc: ExtractedDocument) -> list[CheckResult]:
    return [check(doc) for check in ALL_CHECKS]

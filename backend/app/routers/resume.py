import re
import unicodedata
from urllib.parse import quote

from fastapi import APIRouter, Response

from app.schemas.resume import ResumeData
from app.services.pdf_service import render_resume_pdf
from app.services.resume_render import render_resume_html

router = APIRouter(prefix="/api/resume", tags=["resume"])


def _pdf_filename(name: str) -> str:
    slug = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^\w\s-]", "", slug).strip().replace(" ", "_") or "Resume"
    return f"{slug}_Resume.pdf"


@router.post("/preview")
def preview_resume(data: ResumeData) -> Response:
    """Returns the resume as HTML, for a live preview in the frontend."""
    html = render_resume_html(data)
    return Response(content=html, media_type="text/html")


@router.post("/generate")
def generate_resume(data: ResumeData) -> Response:
    """Returns the resume as a downloadable, ATS-friendly PDF."""
    pdf_bytes = render_resume_pdf(data)
    ascii_filename = _pdf_filename(data.name.strip())
    utf8_filename = quote(f"{data.name.strip()}_Resume.pdf")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": (
                f'attachment; filename="{ascii_filename}"; filename*=UTF-8\'\'{utf8_filename}'
            )
        },
    )

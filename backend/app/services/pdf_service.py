"""Converts rendered resume HTML into a PDF (text stays selectable, which
matters for ATS parsing)."""
from weasyprint import HTML

from app.schemas.resume import ResumeData
from app.services.resume_render import render_resume_html


def render_resume_pdf(data: ResumeData) -> bytes:
    html = render_resume_html(data)
    return HTML(string=html).write_pdf()

"""Renders ResumeData into the ATS-friendly HTML template."""
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.schemas.labels import resolve_labels
from app.schemas.resume import ResumeData

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"

_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "jinja"]),
)


def render_resume_html(data: ResumeData) -> str:
    template = _env.get_template("resume.html.jinja")
    labels = resolve_labels(data.locale, data.labels)
    return template.render(data=data, labels=labels)

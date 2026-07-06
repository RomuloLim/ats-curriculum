import io

from fastapi.testclient import TestClient
from weasyprint import HTML

from app.main import app
from app.schemas.resume import ResumeData
from app.services.pdf_service import render_resume_pdf

client = TestClient(app)

# 1x1 transparent PNG, used to simulate a resume with an embedded image/photo.
TINY_PNG_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
    "+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def _good_resume_pdf() -> bytes:
    data = ResumeData(
        name="Jane Doe",
        title="Software Engineer",
        email="jane.doe@example.com",
        phone_display="+1 (555) 123-4567",
        summary="Experienced software engineer focused on backend systems.",
        skills=[{"group": "Languages", "items": ["Python", "Go"]}],
        experience=[
            {
                "role": "Senior Engineer",
                "company": "Example Corp",
                "date": "2021 — Present",
                "bullets": [
                    "Reduced API latency by 35% by redesigning the caching layer",
                    "Led a team of 4 engineers delivering 12 releases per quarter",
                ],
            }
        ],
        education=[{"title": "B.Sc. Computer Science", "subtitle": "State University", "date": "2016"}],
        languages=[{"name": "English", "level": "Native"}],
    )
    return render_resume_pdf(data)


def _bad_resume_pdf() -> bytes:
    html = f"""
    <html><body>
    <table style="border-collapse: collapse;">
    <tr><td style="border: 1px solid black; padding: 4px;">
    <img src="data:image/png;base64,{TINY_PNG_BASE64}"/></td>
    <td style="border: 1px solid black; padding: 4px;">Jane</td></tr>
    </table>
    </body></html>
    """
    return HTML(string=html).write_pdf()


def test_validate_good_resume_scores_well():
    pdf_bytes = _good_resume_pdf()
    response = client.post(
        "/api/ats/validate",
        files={"file": ("resume.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["score"] >= 70
    ids = {c["id"]: c["severity"] for c in body["checks"]}
    assert ids["contact_info"] == "pass"
    assert ids["images"] == "pass"
    assert ids["parseable_text"] == "pass"


def test_validate_bad_resume_flags_images_and_tables():
    pdf_bytes = _bad_resume_pdf()
    response = client.post(
        "/api/ats/validate",
        files={"file": ("resume.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
    )
    assert response.status_code == 200
    body = response.json()
    ids = {c["id"]: c["severity"] for c in body["checks"]}
    assert ids["images"] == "warning"
    assert ids["tables"] == "warning"
    assert ids["parseable_text"] == "fail"
    assert body["score"] < 70


def test_validate_rejects_unsupported_file_type():
    response = client.post(
        "/api/ats/validate",
        files={"file": ("resume.txt", io.BytesIO(b"hello world"), "text/plain")},
    )
    assert response.status_code == 400


def test_validate_rejects_empty_file():
    response = client.post(
        "/api/ats/validate",
        files={"file": ("resume.pdf", io.BytesIO(b""), "application/pdf")},
    )
    assert response.status_code == 400

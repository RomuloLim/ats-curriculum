from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

SAMPLE_RESUME = {
    "name": "RÔMULO LIMA FONSECA",
    "title": "Software Developer",
    "email": "romulo.lf123@gmail.com",
    "phone_display": "+55 (85) 99272-5107",
    "location": "Ceará, Brazil",
    "summary": "Software Developer with experience in PHP and Laravel.",
    "skills": [{"group": "Programming Languages", "items": ["PHP", "JavaScript"]}],
    "experience": [
        {
            "role": "Mid-level Full Stack Developer",
            "company": "Multintegrada Tecnologia",
            "date": "May 2021 — Present",
            "bullets": ["Maintained and built new features using Laravel and React"],
        }
    ],
    "education": [{"title": "B.Sc. Computer Science", "subtitle": "UECE", "date": "Completed"}],
    "languages": [{"name": "Portuguese", "level": "Native"}],
}


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_generate_pdf():
    response = client.post("/api/resume/generate", json=SAMPLE_RESUME)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content[:4] == b"%PDF"


def test_preview_html_contains_key_sections():
    response = client.post("/api/resume/preview", json=SAMPLE_RESUME)
    assert response.status_code == 200
    html = response.text
    assert "RÔMULO LIMA FONSECA" in html
    assert "Multintegrada Tecnologia" in html
    assert "PHP" in html


def test_generate_requires_name():
    payload = dict(SAMPLE_RESUME)
    payload["name"] = "   "
    response = client.post("/api/resume/generate", json=payload)
    assert response.status_code == 422


def test_locale_labels_are_applied():
    payload = dict(SAMPLE_RESUME)
    payload["locale"] = "pt-BR"
    response = client.post("/api/resume/preview", json=payload)
    assert response.status_code == 200
    assert "Experiência Profissional" in response.text


def test_blank_optional_strings_are_accepted():
    # Mirrors real-world payloads (including the user's own example JSON)
    # where unset optional fields are sent as "" rather than omitted.
    payload = dict(SAMPLE_RESUME)
    payload["website_url"] = ""
    payload["email"] = ""
    response = client.post("/api/resume/generate", json=payload)
    assert response.status_code == 200
    assert response.content[:4] == b"%PDF"

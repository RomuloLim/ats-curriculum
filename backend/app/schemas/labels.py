"""Default section headings per locale, overridable via ResumeData.labels."""

DEFAULT_LABELS: dict[str, dict[str, str]] = {
    "en": {
        "summary": "Summary",
        "skills": "Skills",
        "experience": "Experience",
        "projects": "Projects",
        "education": "Education",
        "languages": "Languages",
        "certifications": "Certifications",
        "links": "Links",
    },
    "pt-BR": {
        "summary": "Resumo",
        "skills": "Habilidades",
        "experience": "Experiência Profissional",
        "projects": "Projetos",
        "education": "Formação Acadêmica",
        "languages": "Idiomas",
        "certifications": "Certificações",
        "links": "Links",
    },
}


def resolve_labels(locale: str, overrides: dict[str, str]) -> dict[str, str]:
    base = dict(DEFAULT_LABELS.get(locale, DEFAULT_LABELS["en"]))
    base.update(overrides)
    return base

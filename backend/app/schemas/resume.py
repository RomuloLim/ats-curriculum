"""Pydantic models for the resume data contract.

This schema is a superset of the JSON format the user already has in
production use (name/title/email/... at the top level, skills grouped by
category, experience/projects/education/languages as lists of objects).
Everything new is optional so existing JSON payloads keep working as-is.
"""
from __future__ import annotations

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

# Optional fields where an empty string (as sent by a form, or by JSON
# payloads like the user's own example with `"website_url": ""`) should be
# treated the same as omitting the field entirely, not as an invalid value.
_BLANKABLE_FIELDS = (
    "title",
    "email",
    "phone_e164",
    "phone_display",
    "location",
    "linkedin_url",
    "github_url",
    "website_url",
    "summary",
)


class SkillGroup(BaseModel):
    group: str
    items: list[str] = Field(default_factory=list)


class Project(BaseModel):
    title: str
    stack: str | None = None
    date: str | None = None
    bullets: list[str] = Field(default_factory=list)


class Experience(BaseModel):
    role: str
    company: str
    date: str
    location: str | None = None
    bullets: list[str] = Field(default_factory=list)


class Education(BaseModel):
    title: str
    subtitle: str | None = None
    date: str | None = None
    location: str | None = None


class Language(BaseModel):
    name: str
    level: str
    note: str | None = None


class Certification(BaseModel):
    title: str
    issuer: str | None = None
    date: str | None = None


class Link(BaseModel):
    label: str
    url: str


class ResumeData(BaseModel):
    name: str
    title: str | None = None
    email: EmailStr | None = None
    phone_e164: str | None = None
    phone_display: str | None = None
    location: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    website_url: str | None = None
    summary: str | None = None

    skills: list[SkillGroup] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    languages: list[Language] = Field(default_factory=list)
    certifications: list[Certification] = Field(default_factory=list)
    links: list[Link] = Field(default_factory=list)

    # BCP-47 locale, used to pick default section headings (see labels.py).
    locale: str = "en"
    # Overrides for section headings, e.g. {"experience": "Experiência"}.
    labels: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def blank_optional_strings_to_none(cls, data):
        if isinstance(data, dict):
            for key in _BLANKABLE_FIELDS:
                if isinstance(data.get(key), str) and not data[key].strip():
                    data[key] = None
        return data

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("name must not be blank")
        return v

export interface SkillGroup {
  group: string;
  items: string[];
}

export interface ExperienceItem {
  role: string;
  company: string;
  date: string;
  location?: string;
  bullets: string[];
}

export interface ProjectItem {
  title: string;
  stack?: string;
  date?: string;
  bullets: string[];
}

export interface EducationItem {
  title: string;
  subtitle?: string;
  date?: string;
  location?: string;
}

export interface LanguageItem {
  name: string;
  level: string;
  note?: string;
}

export interface CertificationItem {
  title: string;
  issuer?: string;
  date?: string;
}

export interface LinkItem {
  label: string;
  url: string;
}

export interface ResumeData {
  name: string;
  title?: string;
  email?: string;
  phone_e164?: string;
  phone_display?: string;
  location?: string;
  linkedin_url?: string;
  github_url?: string;
  website_url?: string;
  summary?: string;
  skills: SkillGroup[];
  experience: ExperienceItem[];
  projects: ProjectItem[];
  education: EducationItem[];
  languages: LanguageItem[];
  certifications: CertificationItem[];
  links: LinkItem[];
  locale: string;
  labels: Record<string, string>;
}

export const emptyResumeData = (): ResumeData => ({
  name: "",
  title: "",
  email: "",
  phone_e164: "",
  phone_display: "",
  location: "",
  linkedin_url: "",
  github_url: "",
  website_url: "",
  summary: "",
  skills: [],
  experience: [],
  projects: [],
  education: [],
  languages: [],
  certifications: [],
  links: [],
  locale: "en",
  labels: {},
});

export interface AtsCheck {
  id: string;
  name: string;
  severity: "pass" | "warning" | "fail";
  message: string;
}

export interface AtsValidationResult {
  score: number;
  verdict: "excellent" | "good" | "needs_work" | "poor";
  checks: AtsCheck[];
}

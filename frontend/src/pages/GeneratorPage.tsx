import { useState } from "react";
import { generateResumePdf } from "../api/client";
import { JsonImport } from "../components/generator/JsonImport";
import { PersonalInfoSection } from "../components/generator/PersonalInfoSection";
import { RepeatingSection } from "../components/generator/RepeatingSection";
import { SummarySection } from "../components/generator/SummarySection";
import type {
  CertificationItem,
  EducationItem,
  ExperienceItem,
  LanguageItem,
  LinkItem,
  ProjectItem,
  ResumeData,
  SkillGroup,
} from "../types/resume";
import { emptyResumeData } from "../types/resume";

export function GeneratorPage() {
  const [data, setData] = useState<ResumeData>(emptyResumeData());
  const [downloading, setDownloading] = useState(false);
  const [downloadError, setDownloadError] = useState<string | null>(null);

  const patch = (p: Partial<ResumeData>) => setData((prev) => ({ ...prev, ...p }));

  const handleDownload = async () => {
    setDownloading(true);
    setDownloadError(null);
    try {
      const blob = await generateResumePdf(data);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${(data.name || "resume").replace(/\s+/g, "_")}_Resume.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      setDownloadError(err instanceof Error ? err.message : "Failed to generate PDF.");
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="page generator-page">
      <h1>Resume Generator</h1>
      <p className="hint">
        Fill in the sections below, or import a JSON file, then download an ATS-friendly PDF.
      </p>

      <JsonImport onImport={setData} />
      <PersonalInfoSection data={data} onChange={patch} />
      <SummarySection data={data} onChange={patch} />

      <RepeatingSection<SkillGroup>
        title="Skills"
        addLabel="skill group"
        items={data.skills}
        setItems={(skills) => patch({ skills })}
        emptyItem={() => ({ group: "", items: [] })}
        itemLabel={(item) => item.group}
        fields={[
          { key: "group", label: "Category", type: "text", placeholder: "Programming Languages" },
          { key: "items", label: "Skills (comma-separated)", type: "taglist", placeholder: "PHP, JavaScript, SQL" },
        ]}
      />

      <RepeatingSection<ExperienceItem>
        title="Experience"
        addLabel="job"
        items={data.experience}
        setItems={(experience) => patch({ experience })}
        emptyItem={() => ({ role: "", company: "", date: "", bullets: [] })}
        itemLabel={(item) => (item.role && item.company ? `${item.role} — ${item.company}` : item.role)}
        fields={[
          { key: "role", label: "Role", type: "text" },
          { key: "company", label: "Company", type: "text" },
          { key: "date", label: "Dates", type: "text", placeholder: "May 2021 — Present" },
          { key: "location", label: "Location", type: "text" },
          { key: "bullets", label: "Bullet points (one per line)", type: "bullets" },
        ]}
      />

      <RepeatingSection<ProjectItem>
        title="Projects"
        addLabel="project"
        items={data.projects}
        setItems={(projects) => patch({ projects })}
        emptyItem={() => ({ title: "", stack: "", bullets: [] })}
        itemLabel={(item) => item.title}
        fields={[
          { key: "title", label: "Title", type: "text" },
          { key: "stack", label: "Tech stack", type: "text" },
          { key: "date", label: "Date", type: "text" },
          { key: "bullets", label: "Bullet points (one per line)", type: "bullets" },
        ]}
      />

      <RepeatingSection<EducationItem>
        title="Education"
        addLabel="entry"
        items={data.education}
        setItems={(education) => patch({ education })}
        emptyItem={() => ({ title: "", subtitle: "", date: "" })}
        itemLabel={(item) => item.title}
        fields={[
          { key: "title", label: "Degree / title", type: "text" },
          { key: "subtitle", label: "Institution", type: "text" },
          { key: "date", label: "Date", type: "text" },
          { key: "location", label: "Location", type: "text" },
        ]}
      />

      <RepeatingSection<CertificationItem>
        title="Certifications"
        addLabel="certification"
        items={data.certifications}
        setItems={(certifications) => patch({ certifications })}
        emptyItem={() => ({ title: "" })}
        itemLabel={(item) => item.title}
        fields={[
          { key: "title", label: "Title", type: "text" },
          { key: "issuer", label: "Issuer", type: "text" },
          { key: "date", label: "Date", type: "text" },
        ]}
      />

      <RepeatingSection<LanguageItem>
        title="Languages"
        addLabel="language"
        items={data.languages}
        setItems={(languages) => patch({ languages })}
        emptyItem={() => ({ name: "", level: "" })}
        itemLabel={(item) => item.name}
        fields={[
          { key: "name", label: "Language", type: "text" },
          { key: "level", label: "Proficiency", type: "text", placeholder: "Native, Intermediate, Basic..." },
          { key: "note", label: "Note", type: "text" },
        ]}
      />

      <RepeatingSection<LinkItem>
        title="Links"
        addLabel="link"
        items={data.links}
        setItems={(links) => patch({ links })}
        emptyItem={() => ({ label: "", url: "" })}
        itemLabel={(item) => item.label}
        fields={[
          { key: "label", label: "Label", type: "text" },
          { key: "url", label: "URL", type: "text" },
        ]}
      />

      <div className="actions">
        <button type="button" onClick={handleDownload} disabled={downloading || !data.name.trim()}>
          {downloading ? "Generating…" : "Download PDF"}
        </button>
        {!data.name.trim() && <span className="hint">Add your name to enable download.</span>}
        {downloadError && <p className="error">{downloadError}</p>}
      </div>
    </div>
  );
}

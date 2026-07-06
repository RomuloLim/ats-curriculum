import type { ResumeData } from "../../types/resume";

interface Props {
  data: ResumeData;
  onChange: (patch: Partial<ResumeData>) => void;
}

const FIELDS: Array<{ key: keyof ResumeData; label: string; placeholder?: string }> = [
  { key: "name", label: "Full name", placeholder: "Jane Doe" },
  { key: "title", label: "Professional title", placeholder: "Software Developer" },
  { key: "email", label: "Email", placeholder: "jane.doe@example.com" },
  { key: "phone_display", label: "Phone (display)", placeholder: "+1 (555) 123-4567" },
  { key: "location", label: "Location", placeholder: "City, Country" },
  { key: "linkedin_url", label: "LinkedIn URL" },
  { key: "github_url", label: "GitHub URL" },
  { key: "website_url", label: "Website URL" },
];

export function PersonalInfoSection({ data, onChange }: Props) {
  return (
    <section className="form-section">
      <h2>Personal Information</h2>
      {FIELDS.map((field) => (
        <label key={String(field.key)} className="field">
          <span>{field.label}</span>
          <input
            type="text"
            placeholder={field.placeholder}
            value={(data[field.key] as string) ?? ""}
            onChange={(e) => onChange({ [field.key]: e.target.value })}
          />
        </label>
      ))}
      <label className="field">
        <span>Résumé language (controls section headings)</span>
        <select value={data.locale} onChange={(e) => onChange({ locale: e.target.value })}>
          <option value="en">English</option>
          <option value="pt-BR">Português (Brasil)</option>
        </select>
      </label>
    </section>
  );
}

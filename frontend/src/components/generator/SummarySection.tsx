import type { ResumeData } from "../../types/resume";

interface Props {
  data: ResumeData;
  onChange: (patch: Partial<ResumeData>) => void;
}

export function SummarySection({ data, onChange }: Props) {
  return (
    <section className="form-section">
      <h2>Summary</h2>
      <label className="field">
        <span>Professional summary</span>
        <textarea
          rows={4}
          placeholder="2-3 sentences highlighting your experience and focus areas."
          value={data.summary ?? ""}
          onChange={(e) => onChange({ summary: e.target.value })}
        />
      </label>
    </section>
  );
}

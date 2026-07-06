import { useRef, useState } from "react";
import type { ResumeData } from "../../types/resume";
import { emptyResumeData } from "../../types/resume";

interface Props {
  onImport: (data: ResumeData) => void;
}

export function JsonImport({ onImport }: Props) {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [pasted, setPasted] = useState("");
  const [error, setError] = useState<string | null>(null);

  const applyJson = (text: string) => {
    try {
      const parsed = JSON.parse(text);
      onImport({ ...emptyResumeData(), ...parsed });
      setError(null);
    } catch {
      setError("That doesn't look like valid JSON. Please check the format and try again.");
    }
  };

  const handleFile = (file: File) => {
    file.text().then(applyJson);
  };

  return (
    <section className="form-section json-import">
      <h2>Import from JSON</h2>
      <p className="hint">
        Already have your data as JSON? Upload the file or paste it below to auto-fill every section.
      </p>
      <div className="json-import-row">
        <input
          ref={fileInputRef}
          type="file"
          accept="application/json"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleFile(file);
          }}
        />
      </div>
      <textarea
        rows={4}
        placeholder="...or paste your JSON here"
        value={pasted}
        onChange={(e) => setPasted(e.target.value)}
      />
      <button type="button" onClick={() => applyJson(pasted)} disabled={!pasted.trim()}>
        Fill form from pasted JSON
      </button>
      {error && <p className="error">{error}</p>}
    </section>
  );
}

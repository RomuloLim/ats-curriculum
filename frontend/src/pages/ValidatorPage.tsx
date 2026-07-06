import { useRef, useState } from "react";
import { validateResumeFile } from "../api/client";
import type { AtsValidationResult } from "../types/resume";

const VERDICT_LABEL: Record<AtsValidationResult["verdict"], string> = {
  excellent: "Excellent",
  good: "Good",
  needs_work: "Needs work",
  poor: "Poor",
};

const SEVERITY_ICON: Record<string, string> = {
  pass: "✓",
  warning: "!",
  fail: "✕",
};

export function ValidatorPage() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [result, setResult] = useState<AtsValidationResult | null>(null);
  const [fileName, setFileName] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFile = async (file: File) => {
    setLoading(true);
    setError(null);
    setResult(null);
    setFileName(file.name);
    try {
      const validation = await validateResumeFile(file);
      setResult(validation);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to validate the file.");
    } finally {
      setLoading(false);
    }
  };

  const onDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    const file = e.dataTransfer.files?.[0];
    if (file) handleFile(file);
  };

  return (
    <div className="page validator-page">
      <h1>ATS Resume Validator</h1>
      <p className="hint">Upload a PDF or DOCX résumé to check how well it will parse in an ATS.</p>

      <div
        className="dropzone"
        onDragOver={(e) => e.preventDefault()}
        onDrop={onDrop}
        onClick={() => fileInputRef.current?.click()}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
          style={{ display: "none" }}
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) handleFile(file);
          }}
        />
        <p>{fileName ?? "Click or drag a PDF/DOCX file here"}</p>
      </div>

      {loading && <p className="hint">Analyzing…</p>}
      {error && <p className="error">{error}</p>}

      {result && (
        <div className="validation-result">
          <div className={`score-badge verdict-${result.verdict}`}>
            <span className="score-value">{result.score}</span>
            <span className="score-label">{VERDICT_LABEL[result.verdict]}</span>
          </div>

          <ul className="check-list">
            {result.checks.map((check) => (
              <li key={check.id} className={`check-item severity-${check.severity}`}>
                <span className="check-icon">{SEVERITY_ICON[check.severity]}</span>
                <div>
                  <strong>{check.name}</strong>
                  <p>{check.message}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

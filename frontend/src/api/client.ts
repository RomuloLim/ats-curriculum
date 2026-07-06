import type { AtsValidationResult, ResumeData } from "../types/resume";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api";

async function assertOk(response: Response): Promise<Response> {
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const body = await response.json();
      detail = body.detail ?? JSON.stringify(body);
    } catch {
      // response body wasn't JSON; fall back to statusText
    }
    throw new Error(detail);
  }
  return response;
}

export async function generateResumePdf(data: ResumeData): Promise<Blob> {
  const response = await fetch(`${API_BASE}/resume/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  await assertOk(response);
  return response.blob();
}

export async function previewResumeHtml(data: ResumeData): Promise<string> {
  const response = await fetch(`${API_BASE}/resume/preview`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  await assertOk(response);
  return response.text();
}

export async function validateResumeFile(file: File): Promise<AtsValidationResult> {
  const formData = new FormData();
  formData.append("file", file);
  const response = await fetch(`${API_BASE}/ats/validate`, {
    method: "POST",
    body: formData,
  });
  await assertOk(response);
  return response.json();
}

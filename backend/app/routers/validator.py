from fastapi import APIRouter, HTTPException, UploadFile

from app.services.ats.extract import extract_document
from app.services.ats.rules import run_checks
from app.services.ats.scorer import score_checks

router = APIRouter(prefix="/api/ats", tags=["ats"])

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


@router.post("/validate")
async def validate_resume(file: UploadFile) -> dict:
    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="File is too large (max 10 MB).")
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    try:
        document = extract_document(file.filename or "", file.content_type or "", file_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    checks = run_checks(document)
    return score_checks(checks)

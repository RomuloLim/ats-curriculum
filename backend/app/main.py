from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import resume, validator

app = FastAPI(title="ATS Curriculum API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(resume.router)
app.include_router(validator.router)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}

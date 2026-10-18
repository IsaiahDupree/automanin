from __future__ import annotations

import os
import uuid
import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .models import RenderRequest, RenderResponse, JobStatus
from .job_manager import JobManager
from .renderer import start_job


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
JOBS_DIR = DATA_DIR / "jobs"
UPLOADS_DIR = DATA_DIR / "uploads"

app = FastAPI(title="AutoManim Tutorial Video Generator API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for artifacts
DATA_DIR.mkdir(parents=True, exist_ok=True)
JOBS_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=str(DATA_DIR), html=True), name="media")

job_manager = JobManager(JOBS_DIR)


@app.get("/")
def root():
    return {
        "name": app.title,
        "version": app.version,
        "endpoints": {
            "render": "POST /render",
            "render_upload": "POST /render/upload",
            "job_status": "GET /jobs/{job_id}",
            "artifacts": "/media/jobs/{job_id}",
        },
    }


@app.post("/render", response_model=RenderResponse)
def render(req: RenderRequest):
    # Minimal validation
    if req.width % 2 != 0 or req.height % 2 != 0:
        raise HTTPException(status_code=422, detail="width and height must be even numbers for encoding")

    job_id = start_job(req, job_manager)
    return RenderResponse(job_id=job_id, status="queued")


@app.get("/jobs/{job_id}", response_model=JobStatus)
def job_status(job_id: str):
    data = job_manager.get(job_id)
    if not data:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobStatus(job_id=job_id, status=data.get("status", "failed"), error=data.get("error"), outputs=data.get("outputs", {}))


@app.post("/render/upload", response_model=RenderResponse)
async def render_upload(
    audio_file: UploadFile = File(...),
    title: str = Form(...),
    prompt: str = Form(...),  # transcript text
    key_concepts: Optional[str] = Form(None),  # JSON list or comma-separated
    content_type: str = Form("concept"),
    width: int = Form(1920),
    height: int = Form(1080),
    quality: str = Form("medium"),
    background_style: Optional[str] = Form(None),
):
    # Validate dims
    if width % 2 != 0 or height % 2 != 0:
        raise HTTPException(status_code=422, detail="width and height must be even numbers for encoding")

    # Parse key_concepts
    kc_list = []
    if key_concepts:
        try:
            parsed = json.loads(key_concepts)
            if isinstance(parsed, list):
                kc_list = [str(x) for x in parsed]
            else:
                kc_list = [s.strip() for s in str(key_concepts).split(',') if s.strip()]
        except Exception:
            kc_list = [s.strip() for s in str(key_concepts).split(',') if s.strip()]

    # Save upload to disk
    ext = Path(audio_file.filename or "").suffix or ".mp3"
    temp_path = UPLOADS_DIR / f"{uuid.uuid4().hex}{ext}"
    data = await audio_file.read()
    with open(temp_path, "wb") as f:
        f.write(data)

    # Build request (tts disabled because audio file provided)
    req = RenderRequest(
        title=title,
        prompt=prompt,
        key_concepts=kc_list,
        content_type=content_type,  # type: ignore[arg-type]
        width=width,
        height=height,
        quality=quality,  # type: ignore[arg-type]
        background_style=background_style,
        tts=None,
    )

    job_id = start_job(req, job_manager, pre_audio_path=temp_path)
    return RenderResponse(job_id=job_id, status="queued")

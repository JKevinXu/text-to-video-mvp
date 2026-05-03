from __future__ import annotations

import uuid
from pathlib import Path
from threading import Lock
from typing import Dict

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .models import CreateJobRequest, Job
from .renderer import render_video

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "outputs"
STATIC_DIR = PROJECT_ROOT / "static"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Text-to-Video MVP", version="0.1.0")
_jobs: Dict[str, Job] = {}
_lock = Lock()


def _set_job(job: Job) -> None:
    with _lock:
        _jobs[job.id] = job


def _render_job(job_id: str) -> None:
    with _lock:
        job = _jobs[job_id]
        job.status = "rendering"
        _jobs[job_id] = job
    try:
        out_path = OUTPUT_DIR / f"{job_id}.mp4"
        render_video(job.prompt, out_path, duration_seconds=job.duration_seconds, style=job.style)
        job.status = "done"
        job.output_url = f"/outputs/{out_path.name}"
        job.error = None
    except Exception as exc:  # pragma: no cover - exact ffmpeg failures vary by host
        job.status = "failed"
        job.error = str(exc)
    _set_job(job)


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.post("/api/jobs", response_model=Job)
def create_job(request: CreateJobRequest, background_tasks: BackgroundTasks) -> Job:
    job = Job(
        id=uuid.uuid4().hex,
        prompt=request.prompt.strip(),
        style=request.style,
        duration_seconds=request.duration_seconds,
        status="queued",
    )
    _set_job(job)
    background_tasks.add_task(_render_job, job.id)
    return job


@app.get("/api/jobs/{job_id}", response_model=Job)
def get_job(job_id: str) -> Job:
    with _lock:
        job = _jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/outputs/{filename}")
def output(filename: str) -> FileResponse:
    if "/" in filename or ".." in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    path = OUTPUT_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Output not found")
    return FileResponse(path, media_type="video/mp4", filename=filename)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

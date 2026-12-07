"""HTTP API used by the frontend: start a job, poll its progress, download the reels."""

import logging
import uuid
import zipfile
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .config import get_settings
from .logging_setup import setup_logging
from .pipeline import STAGES, run_pipeline

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="ClipBot API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# shortcut: in-memory, so jobs vanish on restart and need one worker; move to Redis/DB to scale.
jobs: dict[str, dict[str, Any]] = {}


class ReelRequest(BaseModel):
    url: str


def _new_job() -> dict[str, Any]:
    return {
        "status": "queued",
        "progress": 0,
        "current_stage": None,
        "stages": dict.fromkeys(STAGES, "pending"),
        "files": [],
        "error": None,
    }


def _run_job(job_id: str, url: str) -> None:
    job = jobs[job_id]

    def report(stage: str, status: str, progress: int | None = None) -> None:
        job["stages"][stage] = status
        if status == "processing":
            job["current_stage"] = stage
            job["progress"] = progress

    job["status"] = "processing"
    try:
        reels = run_pipeline(job_id=job_id, youtube_url=url, on_progress=report)
    except Exception as e:
        logger.exception("Job %s failed", job_id)
        job["status"] = "failed"
        job["error"] = str(e)
        return
    job["status"] = "completed"
    job["progress"] = 100
    job["files"] = [str(p) for p in reels]


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "ClipBot Backend Running"}


@app.post("/create-reel")
def create_reel(request: ReelRequest, background_tasks: BackgroundTasks) -> dict[str, str]:
    job_id = str(uuid.uuid4())
    jobs[job_id] = _new_job()
    background_tasks.add_task(_run_job, job_id, request.url)
    return {"message": "Reel creation started", "job_id": job_id}


@app.get("/status/{job_id}")
def check_status(job_id: str) -> dict[str, Any]:
    if job_id not in jobs:
        return {"error": "Invalid job ID"}
    return jobs[job_id]


@app.get("/download-reel/{job_id}/{index}", response_model=None)
def download_reel(job_id: str, index: int) -> FileResponse | dict[str, str]:
    if job_id not in jobs or jobs[job_id]["status"] != "completed":
        return {"error": "Reels not ready"}
    files = jobs[job_id]["files"]
    if not 0 <= index < len(files):
        return {"error": "Invalid reel index"}
    return FileResponse(files[index], media_type="video/mp4", filename=f"reel_{index + 1}.mp4")


@app.get("/download-all/{job_id}", response_model=None)
def download_all_reels(job_id: str) -> FileResponse | dict[str, str]:
    if job_id not in jobs or jobs[job_id]["status"] != "completed":
        return {"error": "Reels not ready"}
    files = jobs[job_id]["files"]
    if not files:
        return {"error": "No reels found"}

    zip_path = Path(files[0]).parent / "all_reels.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        for file in files:
            zf.write(file, Path(file).name)
    return FileResponse(zip_path, media_type="application/zip", filename="reels.zip")

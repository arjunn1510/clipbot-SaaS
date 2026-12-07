"""HTTP API used by the frontend: start a job, poll its progress, download the reels."""

import logging
import uuid
import zipfile
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator

from .config import get_settings
from .logging_setup import setup_logging
from .pipeline import STAGES, run_pipeline

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="ClipBot API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# shortcut: in-memory, so jobs vanish on restart and need one worker; move to Redis/DB to scale.
jobs: dict[str, dict[str, Any]] = {}


# yt-dlp supports ~1800 sites; the API only needs YouTube, so everything else is refused.
ALLOWED_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}


class ReelRequest(BaseModel):
    url: str = Field(max_length=2048)

    @field_validator("url")
    @classmethod
    def _youtube_only(cls, value: str) -> str:
        value = value.strip()
        if "://" not in value:  # the frontend accepts "youtube.com/watch?v=..." without a scheme
            value = f"https://{value}"
        # Backslashes, userinfo and ports are where URL parsers disagree on the real host.
        if "\\" in value or any(c.isspace() or not c.isprintable() for c in value):
            raise ValueError("Only YouTube URLs are supported")
        parts = urlsplit(value)
        if (
            parts.scheme not in ("http", "https")
            or (parts.hostname or "") not in ALLOWED_HOSTS
            or parts.username is not None
            or parts.port is not None
        ):
            raise ValueError("Only YouTube URLs are supported")
        # Rebuilt from the parsed parts, so yt-dlp gets exactly the URL that was checked.
        query = f"?{parts.query}" if parts.query else ""
        return f"https://{parts.hostname}{parts.path}{query}"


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


def _get_job(job_id: str) -> dict[str, Any]:
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]


def _completed_files(job_id: str) -> list[str]:
    job = _get_job(job_id)
    if job["status"] != "completed":
        raise HTTPException(status_code=409, detail="Reels not ready")
    files: list[str] = job["files"]
    return files


@app.get("/status/{job_id}")
def check_status(job_id: str) -> dict[str, Any]:
    return _get_job(job_id)


@app.get("/download-reel/{job_id}/{index}")
def download_reel(job_id: str, index: int) -> FileResponse:
    files = _completed_files(job_id)
    if not 0 <= index < len(files):
        raise HTTPException(status_code=404, detail="Reel not found")
    return FileResponse(files[index], media_type="video/mp4", filename=f"reel_{index + 1}.mp4")


@app.get("/download-all/{job_id}")
def download_all_reels(job_id: str) -> FileResponse:
    files = _completed_files(job_id)
    if not files:
        raise HTTPException(status_code=404, detail="No reels found")

    zip_path = Path(files[0]).parent / "all_reels.zip"
    if not zip_path.exists():  # a finished job's reels never change, so build the zip once
        tmp_path = zip_path.with_name(f"{uuid.uuid4().hex}.zip.tmp")
        with zipfile.ZipFile(tmp_path, "w") as zf:
            for file in files:
                zf.write(file, Path(file).name)
        tmp_path.replace(zip_path)  # atomic, so a concurrent request never sees half a zip
    return FileResponse(zip_path, media_type="application/zip", filename="reels.zip")

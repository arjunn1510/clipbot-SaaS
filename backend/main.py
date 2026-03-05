from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from engine.engine import run_pipeline
import uuid
import zipfile
from pathlib import Path

app = FastAPI(title="ClipBot API 🚀")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔥 In-memory job store
jobs = {}

class ReelRequest(BaseModel):
    url: str


@app.get("/")
def root():
    return {"message": "ClipBot Backend Running 🚀"}


# ────────────────────────────────────────────────
# PIPELINE WRAPPER (WITH STAGE TRACKING)
# ────────────────────────────────────────────────
def reel_pipeline(job_id: str, url: str):
    try:
        jobs[job_id]["status"] = "processing"

        # Call pipeline and allow it to update jobs dict
        final_paths = run_pipeline(
            job_id=job_id,
            youtube_url=url,
            jobs=jobs   # 👈 IMPORTANT
        )

        jobs[job_id]["status"] = "completed"
        jobs[job_id]["progress"] = 100
        jobs[job_id]["files"] = [str(p) for p in final_paths]

    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)


# ────────────────────────────────────────────────
# CREATE REEL
# ────────────────────────────────────────────────
@app.post("/create-reel")
def create_reel(request: ReelRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())

    # 🔥 Full stage structure
    jobs[job_id] = {
        "status": "queued",
        "progress": 0,
        "current_stage": None,
        "stages": {
            "download": "pending",
            "extract_audio": "pending",
            "transcribe": "pending",
            "rank": "pending",
            "cut": "pending",
            "commentary": "pending",
            "tts": "pending",
            "mix": "pending",
            "finalize": "pending"
        },
        "files": [],
        "error": None
    }

    background_tasks.add_task(reel_pipeline, job_id, request.url)

    return {
        "message": "Reel creation started",
        "job_id": job_id
    }


# ────────────────────────────────────────────────
# STATUS
# ────────────────────────────────────────────────
@app.get("/status/{job_id}")
def check_status(job_id: str):
    if job_id not in jobs:
        return {"error": "Invalid job ID"}
    return jobs[job_id]


# ────────────────────────────────────────────────
# DOWNLOAD SINGLE
# ────────────────────────────────────────────────
@app.get("/download-reel/{job_id}/{index}")
def download_reel(job_id: str, index: int):

    if job_id not in jobs or jobs[job_id]["status"] != "completed":
        return {"error": "Reels not ready"}

    files = jobs[job_id]["files"]

    if index < 0 or index >= len(files):
        return {"error": "Invalid reel index"}

    return FileResponse(
        files[index],
        media_type="video/mp4",
        filename=f"reel_{index+1}.mp4"
    )


# ────────────────────────────────────────────────
# DOWNLOAD ALL
# ────────────────────────────────────────────────
@app.get("/download-all/{job_id}")
def download_all_reels(job_id: str):

    if job_id not in jobs or jobs[job_id]["status"] != "completed":
        return {"error": "Reels not ready"}

    files = jobs[job_id]["files"]

    if not files:
        return {"error": "No reels found"}

    zip_path = Path(files[0]).parent / "all_reels.zip"

    with zipfile.ZipFile(zip_path, "w") as zipf:
        for file in files:
            zipf.write(file, Path(file).name)

    return FileResponse(
        zip_path,
        media_type="application/zip",
        filename="reels.zip"
    )
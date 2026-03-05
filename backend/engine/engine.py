import sys
import json
import logging
import random
from pathlib import Path
from typing import Optional

from .downloader import download_video
from .audio_extractor import extract_audio
from .transcriber import transcribe_video
from .selector import rank_segments
from .cutter import cut_highlight
from .commentator import generate_commentary
from .tts import generate_tts
from .mixer import mix_audio


# --------------------------------------------------
# Setup
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS_ROOT = PROJECT_ROOT / "assets"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ------------------------------
# CONFIG
# ------------------------------

PADDING_BEFORE = 25
PADDING_AFTER = 35
COMMENTARY_REACTION_SHIFT = 2.5
MAX_GOALS = 3
COMMENTARY_MODE = "hype"


# --------------------------------------------------
# Context Extraction
# --------------------------------------------------

def extract_context(segments, goal_start, before=30, after=8):
    context_text = ""
    for segment in segments:
        if (
            segment["start"] >= goal_start - before and
            segment["start"] <= goal_start + after
        ):
            context_text += segment["text"] + " "
    return context_text.strip()


# --------------------------------------------------
# Random Music
# --------------------------------------------------

def get_random_music(mode: str, used_tracks: set) -> Path:
    music_folder = ASSETS_ROOT / "music" / mode

    tracks = list(music_folder.glob("*.mp3"))
    if not tracks:
        raise FileNotFoundError(f"No music files found in {music_folder}")

    available_tracks = [t for t in tracks if t not in used_tracks]

    if not available_tracks:
        available_tracks = tracks
        used_tracks.clear()

    selected = random.choice(available_tracks)
    used_tracks.add(selected)

    logging.info(f"🎵 Selected music: {selected.name}")
    return selected


# --------------------------------------------------
# MAIN PIPELINE
# --------------------------------------------------

def run_pipeline(
    job_id: str,
    youtube_url: Optional[str] = None,
    local_video_path: Optional[str | Path] = None,
    jobs: Optional[dict] = None   # 👈 NEW PARAM
):

    if not youtube_url and not local_video_path:
        raise ValueError("Either youtube_url or local_video_path must be provided.")

    logging.info("🚀 Starting AI Highlight Engine")

    # -------------------------
    # Stage updater helper
    # -------------------------

    def update_stage(stage: str, progress: int):
        if jobs and job_id in jobs:
            jobs[job_id]["current_stage"] = stage
            jobs[job_id]["stages"][stage] = "processing"
            jobs[job_id]["progress"] = progress

    run_folder = ASSETS_ROOT / job_id
    run_folder.mkdir(parents=True, exist_ok=True)

    # -------------------------
    # Video Source
    # -------------------------

    if youtube_url:
        update_stage("download", 5)
        logging.info("📥 Downloading from YouTube...")
        video_path = download_video(youtube_url, job_id)

        if jobs and job_id in jobs:
            jobs[job_id]["stages"]["download"] = "completed"

    elif local_video_path:
        local_video_path = Path(local_video_path)
        if not local_video_path.exists():
            raise FileNotFoundError("Provided local video file does not exist.")
        video_path = run_folder / "video.mp4"
        local_video_path.rename(video_path)

    # -------------------------
    # Extract Audio
    # -------------------------

    update_stage("extract_audio", 15)
    audio_path = run_folder / "audio.wav"
    extract_audio(video_path, audio_path)

    if jobs and job_id in jobs:
        jobs[job_id]["stages"]["extract_audio"] = "completed"

    # -------------------------
    # Transcribe
    # -------------------------

    update_stage("transcribe", 30)
    segments_path = run_folder / "segments.json"
    transcribe_video(audio_path, segments_path)

    if jobs and job_id in jobs:
        jobs[job_id]["stages"]["transcribe"] = "completed"

    # -------------------------
    # Rank Segments
    # -------------------------

    update_stage("rank", 45)
    ranked_path = run_folder / "ranked_segments.json"

    ranked_segments = rank_segments(
        segments_path,
        ranked_path,
        MAX_GOALS
    )

    if not ranked_segments:
        raise ValueError("No goals detected in the video.")

    if jobs and job_id in jobs:
        jobs[job_id]["stages"]["rank"] = "completed"

    with open(segments_path, "r", encoding="utf-8") as f:
        full_segments = json.load(f)

    used_music_tracks = set()
    all_outputs = []

    # -------------------------
    # Cut Stage
    # -------------------------

    update_stage("cut", 60)

    # -------------------------
    # Commentary Stage
    # -------------------------

    update_stage("commentary", 70)

    # -------------------------
    # TTS Stage
    # -------------------------

    update_stage("tts", 80)

    # -------------------------
    # Mix Stage
    # -------------------------

    update_stage("mix", 90)

    # -------------------------
    # Process Each Highlight
    # -------------------------

    for segment in ranked_segments:

        rank = segment["rank"]

        adjusted_goal_start = segment["start"] - COMMENTARY_REACTION_SHIFT
        start_time = max(0, adjusted_goal_start - PADDING_BEFORE)
        end_time = segment["end"] + PADDING_AFTER

        highlight_path = run_folder / f"highlight_{rank}.mp4"

        cut_highlight(
            video_path,
            start_time,
            end_time,
            highlight_path,
            vertical=True
        )

        context_text = extract_context(
            full_segments,
            segment["start"]
        )

        commentary_text = generate_commentary(
            context_text,
            event_type=segment["event_type"],
            mode=COMMENTARY_MODE
        )

        commentary_path = run_folder / f"commentary_{rank}.mp3"
        generate_tts(commentary_text, commentary_path)

        selected_music = get_random_music(
            COMMENTARY_MODE,
            used_music_tracks
        )

        final_output = run_folder / f"final_reel_{rank}.mp4"

        commentary_delay = int((PADDING_BEFORE - 3) * 1000)

        mix_audio(
            highlight_path,
            commentary_path,
            selected_music,
            final_output,
            commentary_delay_ms=commentary_delay
        )

        logging.info(f"✅ Reel {rank} completed")
        all_outputs.append(final_output)

    # Mark remaining stages completed
    if jobs and job_id in jobs:
        jobs[job_id]["stages"]["cut"] = "completed"
        jobs[job_id]["stages"]["commentary"] = "completed"
        jobs[job_id]["stages"]["tts"] = "completed"
        jobs[job_id]["stages"]["mix"] = "completed"

    # Finalize
    update_stage("finalize", 98)

    if jobs and job_id in jobs:
        jobs[job_id]["stages"]["finalize"] = "completed"

    logging.info("🏁 Pipeline completed successfully.")
    return all_outputs


# --------------------------------------------------
# CLI Support
# --------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python engine.py <YouTube_URL>")
        sys.exit(1)

    test_job_id = "manual_test"
    outputs = run_pipeline(job_id=test_job_id, youtube_url=sys.argv[1])
    for out in outputs:
        print(f"Reel saved at: {out}")
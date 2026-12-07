"""Orchestrates the stages: video -> audio -> transcript -> goal moments -> finished reels."""

import json
import logging
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any, Protocol

from .audio import extract_audio
from .commentary import generate_commentary
from .config import Settings, get_settings
from .download import download_video
from .editing import cut_highlight, mix_audio, pick_music
from .scoring import RankedSegment, Segment, extract_context, rank_segments
from .transcribe import transcribe
from .tts import generate_tts

logger = logging.getLogger(__name__)

STAGES = (
    "download",
    "extract_audio",
    "transcribe",
    "rank",
    "cut",
    "commentary",
    "tts",
    "mix",
    "finalize",
)
# Steps run once per reel, in this order; together they move progress through this band.
PER_REEL_STAGES = ("cut", "commentary", "tts", "mix")
REEL_PROGRESS_BAND = (60, 95)


class ProgressCallback(Protocol):
    def __call__(self, stage: str, status: str, progress: int | None = None) -> None: ...


def _ignore_progress(stage: str, status: str, progress: int | None = None) -> None:
    pass


def clip_window(goal_start: float, goal_end: float, settings: Settings) -> tuple[float, float]:
    """Return (start, end) of the clip around a detected goal.

    The transcript timestamp is when the commentator reacts, which lags the goal itself,
    so it is shifted back by reaction_shift_s before padding is applied.
    """
    adjusted_start = goal_start - settings.reaction_shift_s
    return max(0, adjusted_start - settings.padding_before_s), goal_end + settings.padding_after_s


def commentary_delay_ms(settings: Settings) -> int:
    """Delay before the AI commentary starts, so it begins just before the goal moment."""
    return int((settings.padding_before_s - settings.commentary_lead_s) * 1000)


def reel_step_progress(reel_index: int, reel_count: int, step: int) -> int:
    """Progress % at the start of `step` (0-3) of reel `reel_index` (0-based) of `reel_count`."""
    low, high = REEL_PROGRESS_BAND
    steps_done = reel_index * len(PER_REEL_STAGES) + step
    return low + (high - low) * steps_done // (reel_count * len(PER_REEL_STAGES))


def _write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _get_video(
    run_folder: Path,
    youtube_url: str | None,
    local_video_path: str | Path | None,
    report: ProgressCallback,
) -> Path:
    video_path = run_folder / "video.mp4"
    if youtube_url:
        report("download", "processing", 5)
        download_video(youtube_url, video_path)
        report("download", "completed")
        return video_path

    assert local_video_path is not None
    source = Path(local_video_path)
    if not source.is_file():
        raise FileNotFoundError(f"Video file not found: {source}")
    if source.resolve() != video_path.resolve():  # re-running on a job's own video.mp4
        shutil.copy2(source, video_path)
    return video_path


def _make_reel(
    goal: RankedSegment,
    video_path: Path,
    segments: list[Segment],
    run_folder: Path,
    used_music: set[Path],
    settings: Settings,
    report_step: Callable[[int], None],
) -> Path:
    rank = goal["rank"]
    report_step(0)
    start, end = clip_window(goal["start"], goal["end"], settings)
    highlight = cut_highlight(
        video_path, start, end, run_folder / f"highlight_{rank}.mp4", settings
    )

    report_step(1)
    context = extract_context(segments, goal["start"])
    script = generate_commentary(context, goal["event_type"], settings.commentary_mode)

    report_step(2)
    voice = generate_tts(script, run_folder / f"commentary_{rank}.mp3")

    report_step(3)
    music = pick_music(settings.music_dir / settings.commentary_mode, used_music)
    reel = mix_audio(
        highlight,
        voice,
        music,
        run_folder / f"final_reel_{rank}.mp4",
        commentary_delay_ms=commentary_delay_ms(settings),
        music_volume=settings.music_volume,
    )
    logger.info("Reel %d completed", rank)
    return reel


def run_pipeline(
    job_id: str,
    youtube_url: str | None = None,
    local_video_path: str | Path | None = None,
    on_progress: ProgressCallback | None = None,
) -> list[Path]:
    """Turn one match video into up to max_goals vertical goal reels; return their paths.

    Intermediate files (audio, transcript, ranking, clips) are kept in output_dir/job_id.
    """
    if not youtube_url and not local_video_path:
        raise ValueError("Either youtube_url or local_video_path must be provided.")

    settings = get_settings()
    report = on_progress or _ignore_progress
    run_folder = settings.output_dir / job_id
    run_folder.mkdir(parents=True, exist_ok=True)
    logger.info("Starting job %s", job_id)

    video_path = _get_video(run_folder, youtube_url, local_video_path, report)

    report("extract_audio", "processing", 15)
    audio_path = extract_audio(video_path, run_folder / "audio.wav")
    report("extract_audio", "completed")

    report("transcribe", "processing", 30)
    segments = transcribe(audio_path)
    _write_json(run_folder / "segments.json", segments)
    report("transcribe", "completed")

    report("rank", "processing", 45)
    goals = rank_segments(segments, settings.max_goals, settings.min_goal_gap_s)
    _write_json(run_folder / "ranked_segments.json", goals)
    if not goals:
        raise ValueError("No goals detected in the video.")
    report("rank", "completed")

    used_music: set[Path] = set()
    reels = []
    for i, goal in enumerate(goals):

        def report_step(step: int, i: int = i) -> None:
            pct = reel_step_progress(i, len(goals), step)
            report(PER_REEL_STAGES[step], "processing", pct)

        reels.append(
            _make_reel(goal, video_path, segments, run_folder, used_music, settings, report_step)
        )
    for stage in PER_REEL_STAGES:
        report(stage, "completed")

    report("finalize", "processing", 98)
    report("finalize", "completed")
    logger.info("Job %s finished: %d reels", job_id, len(reels))
    return reels

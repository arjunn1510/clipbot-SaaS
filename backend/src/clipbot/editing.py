"""Video editing: cutting vertical clips, choosing music and mixing the final audio."""

import logging
import random
from pathlib import Path

from .config import Settings
from .ffmpeg import probe_duration, run_ffmpeg

logger = logging.getLogger(__name__)

REEL_SIZE = "1080:1920"  # 9:16 portrait
AUDIO_SAMPLE_RATE = 44100


def vertical_crop_filter(settings: Settings) -> str:
    """ffmpeg -vf chain: drop the scoreboard strip, crop a portrait window, scale to 1080x1920.

    The window is shifted left of centre for goal alignment. All three values depend on the
    broadcast's scoreboard size and framing, which is why they are settings.
    """
    top = settings.scoreboard_crop_px
    ratio = settings.crop_width_ratio
    shift = settings.crop_left_shift_px
    return (
        f"crop=iw:ih-{top}:0:{top},"
        f"crop=(ih*{ratio}):ih:(iw-(ih*{ratio}))/2 - {shift}:0,"
        f"scale={REEL_SIZE}"
    )


def mix_filter(commentary_delay_ms: int, music_volume: float) -> str:
    """ffmpeg -filter_complex graph: delayed commentary (input 1) over quiet music (input 2)."""
    delay = (
        f",adelay={commentary_delay_ms}|{commentary_delay_ms}" if commentary_delay_ms > 0 else ""
    )
    return (
        f"[1:a]aresample={AUDIO_SAMPLE_RATE},volume=1.0{delay}[a1];"
        f"[2:a]aresample={AUDIO_SAMPLE_RATE},volume={music_volume}[a2];"
        "[a1][a2]amix=inputs=2:dropout_transition=0[aout]"
    )


def cut_highlight(
    video_path: Path,
    start_time: float,
    end_time: float,
    output_path: Path,
    settings: Settings,
    vertical: bool = True,
) -> Path:
    """Cut [start_time, end_time] out of the video (clamped to its length), without audio."""
    start_time = max(0, start_time)
    end_time = min(probe_duration(video_path), end_time)

    args = [
        "-ss", str(start_time),
        "-to", str(end_time),
        "-i", str(video_path),
        "-an",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
    ]  # fmt: skip
    if vertical:
        args += ["-vf", vertical_crop_filter(settings)]
    run_ffmpeg([*args, str(output_path)])

    logger.info("Highlight saved: %s", output_path.name)
    return output_path


def pick_music(music_dir: Path, used_tracks: set[Path]) -> Path:
    """Pick a random .mp3 from music_dir, avoiding tracks in used_tracks until all were used."""
    tracks = list(music_dir.glob("*.mp3"))
    if not tracks:
        raise FileNotFoundError(
            f"No .mp3 files in {music_dir}. Add background music there or set MUSIC_DIR."
        )

    available = [t for t in tracks if t not in used_tracks]
    if not available:
        available = tracks
        used_tracks.clear()

    selected = random.choice(available)
    used_tracks.add(selected)
    logger.info("Selected music: %s", selected.name)
    return selected


def mix_audio(
    video_path: Path,
    commentary_path: Path,
    music_path: Path,
    output_path: Path,
    commentary_delay_ms: int,
    music_volume: float,
) -> Path:
    """Add commentary and looped background music to a silent clip; output ends with the clip."""
    run_ffmpeg(
        [
            "-i", str(video_path),
            "-i", str(commentary_path),
            "-stream_loop", "-1",
            "-i", str(music_path),
            "-filter_complex", mix_filter(commentary_delay_ms, music_volume),
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-shortest",
            str(output_path),
        ]
    )  # fmt: skip
    logger.info("Final reel created: %s", output_path.name)
    return output_path

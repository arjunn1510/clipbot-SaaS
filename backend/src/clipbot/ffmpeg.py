"""Thin wrappers around the ffmpeg and ffprobe command-line tools."""

import logging
import subprocess
from pathlib import Path

from .config import get_settings

logger = logging.getLogger(__name__)


def _run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    timeout = get_settings().ffmpeg_timeout_s
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=timeout)
    except FileNotFoundError as e:
        raise RuntimeError(
            f"{cmd[0]} not found. Install FFmpeg or set FFMPEG_PATH/FFPROBE_PATH."
        ) from e
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(f"{cmd[0]} timed out after {timeout}s") from e
    except subprocess.CalledProcessError as e:
        # ffmpeg prints its banner first; the actual error is at the end of stderr.
        tail = "\n".join((e.stderr or "").strip().splitlines()[-5:])
        logger.error("%s failed (exit %s):\n%s", cmd[0], e.returncode, tail)
        raise RuntimeError(
            f"{cmd[0]} failed: {tail.splitlines()[-1] if tail else 'unknown error'}"
        ) from e


def run_ffmpeg(args: list[str]) -> None:
    """Run ffmpeg with the given arguments, overwriting outputs (-y)."""
    _run([get_settings().ffmpeg_path, "-y", *args])


def probe_duration(video_path: Path) -> float:
    """Return the duration of a media file in seconds."""
    result = _run(
        [
            get_settings().ffprobe_path,
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_path),
        ]
    )  # fmt: skip
    try:
        return float(result.stdout.strip())
    except ValueError as e:
        raise RuntimeError(
            f"Could not read the duration of {video_path.name}; is it a valid video?"
        ) from e

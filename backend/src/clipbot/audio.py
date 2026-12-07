"""Audio extraction for transcription."""

import logging
from pathlib import Path

from .ffmpeg import run_ffmpeg

logger = logging.getLogger(__name__)


def extract_audio(video_path: Path, output_path: Path) -> Path:
    """Write the video's audio track as 16 kHz mono 16-bit WAV, the input format Whisper expects."""
    run_ffmpeg(
        [
            "-i", str(video_path),
            "-vn",
            "-acodec", "pcm_s16le",
            "-ar", "16000",
            "-ac", "1",
            str(output_path),
        ]
    )  # fmt: skip
    logger.info("Audio extracted: %s", output_path.name)
    return output_path

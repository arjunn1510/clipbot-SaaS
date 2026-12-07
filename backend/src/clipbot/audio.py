import subprocess
import logging
from pathlib import Path


FFMPEG_PATH = "ffmpeg"


def extract_audio(video_path: Path, output_path: Path) -> Path:
    """
    Extracts audio from video and saves as WAV for Whisper.
    Returns audio file path.
    """

    try:
        if output_path.exists():
            output_path.unlink()

        command = [
            FFMPEG_PATH,
            "-y",
            "-i", str(video_path),
            "-vn",
            "-acodec", "pcm_s16le",
            "-ar", "16000",
            "-ac", "1",
            str(output_path)
        ]

        subprocess.run(command, check=True)

        logging.info(f"🔊 Audio extracted: {output_path.name}")

        return output_path

    except subprocess.CalledProcessError as e:
        logging.error(f"Audio extraction failed: {e}")
        raise

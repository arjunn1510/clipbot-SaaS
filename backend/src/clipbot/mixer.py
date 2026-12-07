import subprocess
import logging
from pathlib import Path


FFMPEG_PATH = "ffmpeg"


def mix_audio(
    video_path: Path,
    commentary_path: Path,
    music_path: Path,
    output_path: Path,
    commentary_delay_ms: int = 0
) -> Path:
    """
    Mixes commentary + background music with highlight video.
    Returns final reel path.
    """

    try:
        if output_path.exists():
            output_path.unlink()

        delay_filter = (
            f"[1:a]aresample=44100,volume=1.0"
            f"{',adelay=' + str(commentary_delay_ms) + '|' + str(commentary_delay_ms) if commentary_delay_ms > 0 else ''}[a1];"
        )

        filter_complex = (
            delay_filter +
            "[2:a]aresample=44100,volume=0.18[a2];"
            "[a1][a2]amix=inputs=2:dropout_transition=0[aout]"
        )

        command = [
            FFMPEG_PATH,
            "-y",

            # Inputs
            "-i", str(video_path),
            "-i", str(commentary_path),
            "-stream_loop", "-1",
            "-i", str(music_path),

            "-filter_complex", filter_complex,

            # Map streams
            "-map", "0:v:0",
            "-map", "[aout]",

            # Encoding
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",

            "-shortest",

            str(output_path)
        ]

        subprocess.run(command, check=True)

        logging.info(f"🎧 Final reel created: {output_path.name}")

        return output_path

    except subprocess.CalledProcessError as e:
        logging.error(f"FFmpeg mixing failed: {e}")
        raise

    except Exception as e:
        logging.error(f"Audio mixing failed: {e}")
        raise

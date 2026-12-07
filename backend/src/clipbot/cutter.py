import subprocess
import logging
from pathlib import Path


FFMPEG_PATH = "ffmpeg"
FFPROBE_PATH = "ffprobe"


# --------------------------------------------------
# Get Video Duration
# --------------------------------------------------

def get_video_duration(video_file: Path) -> float:
    result = subprocess.run(
        [
            FFPROBE_PATH,
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video_file)
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True
    )

    return float(result.stdout.strip())


# --------------------------------------------------
# Highlight Cutter (Precise Scoreboard Removal)
# --------------------------------------------------

def cut_highlight(
    video_path: Path,
    start_time: float,
    end_time: float,
    output_path: Path,
    vertical: bool = True
) -> Path:

    try:
        video_duration = get_video_duration(video_path)

        start_time = max(0, start_time)
        end_time = min(video_duration, end_time)

        if output_path.exists():
            output_path.unlink()

        if vertical:

            # ------------------------------
            # TUNABLE PARAMETERS
            # ------------------------------

            TOP_TRIM = 110            # removes scoreboard fully
            ZOOM_WIDTH_RATIO = 0.80  # slight zoom-out
            LEFT_SHIFT = 50         # shift left for goal alignment

            vf_filter = (
                # Step 1: Remove scoreboard area
                f"crop=iw:ih-{TOP_TRIM}:0:{TOP_TRIM},"

                # Step 2: Vertical crop with left shift
                f"crop=(ih*{ZOOM_WIDTH_RATIO}):ih:"
                f"(iw-(ih*{ZOOM_WIDTH_RATIO}))/2 - {LEFT_SHIFT}:0,"

                # Step 3: Scale to vertical
                "scale=1080:1920"
            )

        else:
            vf_filter = None

        command = [
            FFMPEG_PATH,
            "-y",
            "-ss", str(start_time),
            "-to", str(end_time),
            "-i", str(video_path),
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "23"
        ]

        if vf_filter:
            command.extend(["-vf", vf_filter])

        command.append(str(output_path))

        subprocess.run(command, check=True)

        logging.info(f"🎬 Vertical highlight saved: {output_path.name}")

        return output_path

    except subprocess.CalledProcessError as e:
        logging.error(f"FFmpeg failed: {e}")
        raise

    except Exception as e:
        logging.error(f"Cutting failed: {e}")
        raise

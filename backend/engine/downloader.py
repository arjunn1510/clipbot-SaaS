from pathlib import Path
import yt_dlp

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS = PROJECT_ROOT / "assets"
ASSETS.mkdir(exist_ok=True)


def download_video(url: str, job_id: str) -> Path:
    """
    Downloads YouTube video into a job-specific folder.
    Returns the saved file path.
    """

    # Create job-specific folder
    job_folder = ASSETS / job_id
    job_folder.mkdir(parents=True, exist_ok=True)

    output_path = job_folder / "video.mp4"

    ydl_opts = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4",
        "merge_output_format": "mp4",
        "outtmpl": str(output_path),
        "quiet": True,
        "noplaylist": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    return output_path
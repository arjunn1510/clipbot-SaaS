"""Video download via yt-dlp."""

import logging
from pathlib import Path

import yt_dlp
from yt_dlp.utils import DownloadError

logger = logging.getLogger(__name__)


def download_video(url: str, output_path: Path) -> Path:
    """Download a single YouTube video (no playlists) as MP4 to output_path."""
    options = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4",
        "merge_output_format": "mp4",
        "outtmpl": str(output_path),
        "quiet": True,
        "noplaylist": True,
        # Only YouTube extractors; never the generic one that fetches arbitrary URLs.
        "allowed_extractors": ["youtube", "youtube:.*"],
    }
    try:
        with yt_dlp.YoutubeDL(options) as ydl:  # type: ignore[arg-type]  # yt-dlp's TypedDict is private
            ydl.download([url])
    except DownloadError as e:
        raise RuntimeError(f"Could not download video from {url}") from e
    logger.info("Downloaded %s", output_path.name)
    return output_path

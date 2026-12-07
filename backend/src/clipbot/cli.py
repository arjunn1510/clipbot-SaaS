"""Command-line entry point: `clipbot <youtube-url | video-file>`."""

import argparse
import logging
import sys
import uuid

from .logging_setup import setup_logging
from .pipeline import run_pipeline

logger = logging.getLogger(__name__)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="clipbot",
        description="Create vertical goal reels from a football match video. "
        "Settings come from environment variables / backend/.env.",
    )
    parser.add_argument("source", help="YouTube URL or path to a local video file")
    parser.add_argument("--job-id", help="output folder name (default: random UUID)")
    args = parser.parse_args(argv)

    setup_logging()
    job_id = args.job_id or str(uuid.uuid4())
    is_url = args.source.startswith(("http://", "https://"))
    try:
        reels = run_pipeline(
            job_id=job_id,
            youtube_url=args.source if is_url else None,
            local_video_path=None if is_url else args.source,
        )
    except Exception as e:
        logger.error("Failed: %s", e)
        return 1

    for reel in reels:
        print(reel)  # stdout carries only the result paths, so it can be piped
    return 0


if __name__ == "__main__":
    sys.exit(main())

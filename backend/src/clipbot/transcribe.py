"""Speech-to-text with OpenAI Whisper."""

import logging
from functools import cache
from pathlib import Path
from typing import Any

from .config import get_settings
from .scoring import Segment

logger = logging.getLogger(__name__)


@cache
def get_model() -> Any:  # whisper ships no type stubs
    """Load the Whisper model once per process; loading takes seconds and hundreds of MB."""
    import whisper  # imported lazily so the API and tests start without loading torch

    name = get_settings().whisper_model
    logger.info("Loading Whisper model '%s'", name)
    return whisper.load_model(name)


def transcribe(audio_path: Path) -> list[Segment]:
    """Transcribe an audio file into timestamped text segments."""
    logger.info("Transcribing %s", audio_path.name)
    result = get_model().transcribe(str(audio_path))
    segments: list[Segment] = [
        {"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip()}
        for s in result["segments"]
    ]
    logger.info("Transcription complete: %d segments", len(segments))
    return segments

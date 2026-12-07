"""Text-to-speech with Microsoft Edge neural voices (edge-tts)."""

import asyncio
import logging
import time
from pathlib import Path

import edge_tts

from .config import get_settings

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3
RETRY_DELAY_S = 2.0
# Pause after each success; back-to-back requests to the free endpoint get throttled.
RATE_LIMIT_PAUSE_S = 1.5


async def _synthesize(text: str, output_path: Path, voice: str) -> None:
    await edge_tts.Communicate(text, voice).save(str(output_path))


def generate_tts(text: str, output_path: Path) -> Path:
    """Speak text to an MP3 file, retrying transient network failures."""
    voice = get_settings().tts_voice
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            asyncio.run(_synthesize(text, output_path, voice))
        except Exception as e:  # edge-tts raises several unrelated network error types
            logger.warning("TTS attempt %d/%d failed: %s", attempt, MAX_ATTEMPTS, e)
            time.sleep(RETRY_DELAY_S)
            if attempt == MAX_ATTEMPTS:
                raise RuntimeError(f"Text-to-speech failed after {MAX_ATTEMPTS} attempts") from e
        else:
            logger.info("TTS generated: %s", output_path.name)
            time.sleep(RATE_LIMIT_PAUSE_S)
            return output_path
    raise AssertionError("unreachable")

import asyncio
import logging
import time
from pathlib import Path
import edge_tts


# --------------------------------------------------
# Async Generator
# --------------------------------------------------

async def _generate_speech_async(text: str, output_path: Path, voice: str):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(output_path))


# --------------------------------------------------
# Public Function (With Retry)
# --------------------------------------------------

def generate_tts(
    text: str,
    output_path: Path,
    voice: str = "en-US-GuyNeural",
    max_retries: int = 3
) -> Path:
    """
    Generates neural TTS audio with retry mechanism.
    """

    attempt = 0

    while attempt < max_retries:
        try:
            if output_path.exists():
                output_path.unlink()

            asyncio.run(_generate_speech_async(text, output_path, voice))

            logging.info(f"🎙 TTS generated: {output_path.name}")

            # Small delay to avoid rate limiting
            time.sleep(1.5)

            return output_path

        except Exception as e:
            attempt += 1
            logging.warning(
                f"TTS attempt {attempt} failed. Retrying..."
            )
            time.sleep(2)

            if attempt >= max_retries:
                logging.error(f"TTS generation failed permanently: {e}")
                raise

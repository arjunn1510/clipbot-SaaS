"""Commentary script generation with Google Gemini."""

import logging
from functools import cache

from google import genai
from google.genai import types

from .config import CommentaryMode, get_settings

logger = logging.getLogger(__name__)

COMMENTARY_MODES: dict[CommentaryMode, str] = {
    "hype": """
You are a high-energy football YouTube commentator.

Create exciting, viral-style football commentary.

IMPORTANT:
- This is a CONFIRMED event.
- Do NOT describe it as offside or ruled out.
- Optimize for text-to-speech.
- Use natural flowing sentences.
- Avoid excessive capital letters.
- Avoid repeating letters like GOOOOAL.
- Use punctuation for rhythm.
- Keep it under 20 seconds.
- Make it energetic but smooth when spoken aloud.
""",
    "tactical": """
You are a tactical football analyst.

Explain the build-up play, positioning, and key decisions.

IMPORTANT:
- This is a CONFIRMED event.
- Do NOT describe it as offside or ruled out.
- Optimize for text-to-speech.
- Keep it under 25 seconds.
- Sound clear and professional.
""",
    "dramatic": """
You are a cinematic sports storyteller.

Narrate the moment with tension and emotion.

IMPORTANT:
- This is a CONFIRMED event.
- Do NOT describe it as offside or ruled out.
- Optimize for text-to-speech.
- Keep it under 25 seconds.
- Make it feel dramatic but natural when spoken.
""",
}


@cache
def get_client() -> genai.Client:
    """Create the Gemini client once per process."""
    settings = get_settings()
    if settings.google_api_key is None:
        raise RuntimeError("GOOGLE_API_KEY is not set. Add it to backend/.env (see .env.example).")
    return genai.Client(
        api_key=settings.google_api_key.get_secret_value(),
        http_options=types.HttpOptions(timeout=settings.gemini_timeout_s * 1000),
    )


def build_prompt(context_text: str, event_type: str, mode: CommentaryMode) -> str:
    """Build the full prompt: persona for the mode, event type and transcript context."""
    return f"""
{COMMENTARY_MODES[mode]}

Event Type: {event_type.upper()}

Match Context:
{context_text}

Generate ONLY the commentary script.
No JSON.
No explanation.
No formatting symbols.
"""


def generate_commentary(context_text: str, event_type: str, mode: CommentaryMode) -> str:
    """Ask Gemini for a spoken commentary script about one event."""
    response = get_client().models.generate_content(
        model=get_settings().gemini_model,
        contents=build_prompt(context_text, event_type, mode),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty response (possibly blocked by safety filters)")
    # The model sometimes wraps the script in a markdown code fence despite the instructions.
    script = response.text.strip().replace("```", "").strip()
    logger.info("Commentary generated (%d chars)", len(script))
    return script

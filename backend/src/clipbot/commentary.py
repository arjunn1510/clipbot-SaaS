import os
import logging
from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# Gemini Client (Load Once)
# --------------------------------------------------

_client = None

def get_client():
    global _client
    if _client is None:
        load_dotenv()
        api_key = os.getenv("GOOGLE_API_KEY")

        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment.")

        _client = genai.Client(api_key=api_key)

    return _client


# --------------------------------------------------
# Commentary Modes
# --------------------------------------------------

COMMENTARY_MODES = {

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
"""
}


# --------------------------------------------------
# Generate Commentary
# --------------------------------------------------

def generate_commentary(
    context_text: str,
    event_type: str = "goal",
    mode: str = "hype"
) -> str:
    """
    Generates AI commentary for a given event.
    Returns commentary text.
    """

    try:
        client = get_client()

        system_prompt = COMMENTARY_MODES.get(mode, COMMENTARY_MODES["hype"])

        prompt = f"""
{system_prompt}

Event Type: {event_type.upper()}

Match Context:
{context_text}

Generate ONLY the commentary script.
No JSON.
No explanation.
No formatting symbols.
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        commentary_script = response.text.strip()

        # Clean accidental markdown
        commentary_script = commentary_script.replace("```", "").strip()

        logging.info("🎙 Commentary generated successfully")

        return commentary_script

    except Exception as e:
        logging.error(f"Commentary generation failed: {e}")
        raise

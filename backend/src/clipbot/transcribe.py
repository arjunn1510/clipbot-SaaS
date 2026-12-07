import whisper
import json
import logging
from pathlib import Path


# --------------------------------------------------
# Load Whisper Model (Load Once)
# --------------------------------------------------

_model = None

def get_model():
    global _model
    if _model is None:
        logging.info("🔄 Loading Whisper model...")
        _model = whisper.load_model("base")
    return _model


# --------------------------------------------------
# Transcription Function
# --------------------------------------------------

def transcribe_video(audio_path: Path, output_path: Path) -> Path:
    """
    Transcribes given audio file and saves segments.json.
    Returns path to segments.json.
    """

    try:
        model = get_model()

        logging.info("🎙 Transcribing audio...")
        result = model.transcribe(str(audio_path))

        segments = []

        for segment in result["segments"]:
            segments.append({
                "start": round(segment["start"], 2),
                "end": round(segment["end"], 2),
                "text": segment["text"].strip()
            })

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(segments, f, indent=2)

        logging.info("✅ Transcription complete")

        return output_path

    except Exception as e:
        logging.error(f"Transcription failed: {e}")
        raise

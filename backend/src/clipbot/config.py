"""Runtime settings, read from environment variables or backend/.env."""

from functools import cache
from pathlib import Path
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]

CommentaryMode = Literal["hype", "tactical", "dramatic"]


class Settings(BaseSettings):
    """All tunables in one place. Each field maps to the upper-case env var of the same name."""

    model_config = SettingsConfigDict(env_file=(BACKEND_DIR / ".env", ".env"), extra="ignore")

    google_api_key: SecretStr | None = None

    output_dir: Path = BACKEND_DIR / "assets"
    music_dir: Path = BACKEND_DIR / "assets" / "music"

    ffmpeg_path: str = "ffmpeg"
    ffprobe_path: str = "ffprobe"
    ffmpeg_timeout_s: int = 1800

    whisper_model: str = "base"
    gemini_model: str = "gemini-2.5-flash"
    gemini_timeout_s: int = 60
    tts_voice: str = "en-US-GuyNeural"
    commentary_mode: CommentaryMode = "hype"

    max_goals: int = 3
    min_goal_gap_s: float = 180
    reaction_shift_s: float = 2.5
    padding_before_s: float = 25
    padding_after_s: float = 35
    commentary_lead_s: float = 3
    music_volume: float = 0.18

    scoreboard_crop_px: int = 110
    crop_width_ratio: float = 0.8
    crop_left_shift_px: int = 50

    cors_origins: list[str] = ["http://localhost:3000"]


@cache
def get_settings() -> Settings:
    """Return the process-wide settings (cached; call get_settings.cache_clear() in tests)."""
    return Settings()

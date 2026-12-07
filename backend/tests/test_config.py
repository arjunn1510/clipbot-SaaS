from pathlib import Path

import pytest
from pydantic import ValidationError

from clipbot.config import Settings
from clipbot.pipeline import clip_window, commentary_delay_ms, reel_step_progress


def test_defaults_match_original_constants() -> None:
    s = Settings(_env_file=None)  # type: ignore[call-arg]  # pydantic-settings init kwarg
    assert (s.padding_before_s, s.padding_after_s, s.reaction_shift_s) == (25, 35, 2.5)
    assert (s.max_goals, s.min_goal_gap_s, s.commentary_mode) == (3, 180, "hype")
    assert s.google_api_key is None


def test_env_vars_override_defaults(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("MAX_GOALS", "5")
    monkeypatch.setenv("OUTPUT_DIR", str(tmp_path))
    monkeypatch.setenv("CORS_ORIGINS", '["https://example.com"]')
    s = Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.max_goals == 5
    assert s.output_dir == tmp_path
    assert s.cors_origins == ["https://example.com"]


def test_api_key_is_hidden_in_repr(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GOOGLE_API_KEY", "secret-value")
    s = Settings(_env_file=None)  # type: ignore[call-arg]
    assert "secret-value" not in repr(s)
    assert s.google_api_key is not None
    assert s.google_api_key.get_secret_value() == "secret-value"


def test_invalid_commentary_mode_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("COMMENTARY_MODE", "angry")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)  # type: ignore[call-arg]


def test_clip_window_pads_and_clamps_at_zero() -> None:
    s = Settings(_env_file=None)  # type: ignore[call-arg]
    assert clip_window(100.0, 101.0, s) == (100.0 - 2.5 - 25, 101.0 + 35)
    assert clip_window(10.0, 11.0, s) == (0, 46.0)


def test_commentary_delay() -> None:
    assert commentary_delay_ms(Settings(_env_file=None)) == 22_000  # type: ignore[call-arg]


def test_reel_progress_spreads_over_band() -> None:
    assert reel_step_progress(0, 1, 0) == 60
    assert reel_step_progress(0, 1, 3) == 86
    values = [reel_step_progress(i, 3, step) for i in range(3) for step in range(4)]
    assert values == sorted(values)
    assert values[0] == 60 and values[-1] < 95

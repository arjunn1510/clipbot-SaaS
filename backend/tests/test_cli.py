from pathlib import Path
from typing import Any

import pytest

from clipbot import cli


def test_url_source(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    seen: dict[str, Any] = {}

    def fake_pipeline(**kwargs: Any) -> list[Path]:
        seen.update(kwargs)
        return [Path("out/final_reel_1.mp4")]

    monkeypatch.setattr(cli, "run_pipeline", fake_pipeline)
    assert cli.main(["https://www.youtube.com/watch?v=x", "--job-id", "demo"]) == 0
    assert seen == {
        "job_id": "demo",
        "youtube_url": "https://www.youtube.com/watch?v=x",
        "local_video_path": None,
    }
    assert capsys.readouterr().out.strip() == str(Path("out/final_reel_1.mp4"))


def test_file_source_and_failure_exit_code(monkeypatch: pytest.MonkeyPatch) -> None:
    def failing_pipeline(**kwargs: Any) -> list[Path]:
        assert kwargs["local_video_path"] == "match.mp4"
        raise FileNotFoundError("Video file not found: match.mp4")

    monkeypatch.setattr(cli, "run_pipeline", failing_pipeline)
    assert cli.main(["match.mp4"]) == 1

"""Failure paths at the edges: missing tools, bad videos, API and network failures."""

import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
import yt_dlp
from yt_dlp.utils import DownloadError

from clipbot import commentary, ffmpeg, pipeline, tts
from clipbot.config import Settings
from clipbot.download import download_video
from clipbot.editing import mix_filter, pick_music


def _raise(exc: BaseException) -> Any:
    def fail(*args: Any, **kwargs: Any) -> Any:
        raise exc

    return fail


def test_missing_ffmpeg_binary(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(subprocess, "run", _raise(FileNotFoundError()))
    with pytest.raises(RuntimeError, match="not found. Install FFmpeg"):
        ffmpeg.run_ffmpeg(["-i", "x.mp4", "y.wav"])


def test_ffmpeg_failure_reports_last_stderr_line(monkeypatch: pytest.MonkeyPatch) -> None:
    error = subprocess.CalledProcessError(1, ["ffmpeg"], stderr="banner\nx.mp4: Invalid data")
    monkeypatch.setattr(subprocess, "run", _raise(error))
    with pytest.raises(RuntimeError, match="x.mp4: Invalid data"):
        ffmpeg.run_ffmpeg(["-i", "x.mp4", "y.wav"])


def test_ffmpeg_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(subprocess, "run", _raise(subprocess.TimeoutExpired("ffmpeg", 1)))
    with pytest.raises(RuntimeError, match="timed out"):
        ffmpeg.run_ffmpeg([])


def test_probe_duration_rejects_non_numeric(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: SimpleNamespace(stdout="N/A\n"))
    with pytest.raises(RuntimeError, match="valid video"):
        ffmpeg.probe_duration(Path("bad.mp4"))


def test_download_error_is_wrapped(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    class FailingYDL:
        def __init__(self, opts: dict[str, Any]) -> None: ...
        def __enter__(self) -> "FailingYDL":
            return self

        def __exit__(self, *exc: object) -> None: ...
        def download(self, urls: list[str]) -> None:
            raise DownloadError("404")

    monkeypatch.setattr(yt_dlp, "YoutubeDL", FailingYDL)
    with pytest.raises(RuntimeError, match="Could not download"):
        download_video("https://www.youtube.com/watch?v=x", tmp_path / "v.mp4")


def test_missing_local_video(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OUTPUT_DIR", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="Video file not found"):
        pipeline.run_pipeline("job", local_video_path=tmp_path / "nope.mp4")


def test_pipeline_needs_a_source() -> None:
    with pytest.raises(ValueError, match="Either youtube_url or local_video_path"):
        pipeline.run_pipeline("job")


def test_missing_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(commentary, "get_settings", lambda: Settings(_env_file=None))  # type: ignore[call-arg]
    with pytest.raises(RuntimeError, match="GOOGLE_API_KEY is not set"):
        commentary.get_client()


def test_empty_gemini_response(monkeypatch: pytest.MonkeyPatch) -> None:
    client = SimpleNamespace(
        models=SimpleNamespace(generate_content=lambda **kw: SimpleNamespace(text=None))
    )
    monkeypatch.setattr(commentary, "get_client", lambda: client)
    with pytest.raises(RuntimeError, match="empty response"):
        commentary.generate_commentary("context", "goal", "hype")


def test_tts_retries_then_fails(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    calls: list[str] = []

    async def flaky(text: str, path: Path, voice: str) -> None:
        calls.append(text)
        raise ConnectionError("network down")

    monkeypatch.setattr(tts, "_synthesize", flaky)
    monkeypatch.setattr(tts.time, "sleep", lambda s: None)
    with pytest.raises(RuntimeError, match="after 3 attempts"):
        tts.generate_tts("hello", tmp_path / "out.mp3")
    assert len(calls) == 3


def test_tts_succeeds_after_retry(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    attempts: list[int] = []

    async def flaky_once(text: str, path: Path, voice: str) -> None:
        attempts.append(1)
        if len(attempts) == 1:
            raise ConnectionError("blip")

    monkeypatch.setattr(tts, "_synthesize", flaky_once)
    monkeypatch.setattr(tts.time, "sleep", lambda s: None)
    assert tts.generate_tts("hello", tmp_path / "out.mp3") == tmp_path / "out.mp3"
    assert len(attempts) == 2


def test_pick_music_empty_folder(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="No .mp3 files"):
        pick_music(tmp_path, set())


def test_pick_music_uses_every_track_before_repeating(tmp_path: Path) -> None:
    for name in ("a.mp3", "b.mp3", "c.mp3"):
        (tmp_path / name).touch()
    used: set[Path] = set()
    first_round = {pick_music(tmp_path, used) for _ in range(3)}
    assert len(first_round) == 3


def test_mix_filter_without_delay() -> None:
    assert ",adelay" not in mix_filter(0, 0.18)
    assert "adelay=500|500" in mix_filter(500, 0.18)


def test_local_video_is_copied_not_moved(tmp_path: Path) -> None:
    source = tmp_path / "match.mp4"
    source.write_bytes(b"video")
    run_folder = tmp_path / "job"
    run_folder.mkdir()

    video = pipeline._get_video(run_folder, None, source, pipeline._ignore_progress)

    assert source.read_bytes() == b"video"
    assert video == run_folder / "video.mp4"
    assert video.read_bytes() == b"video"
    # Re-running on the job's own copy must not fail with "same file".
    assert pipeline._get_video(run_folder, None, video, pipeline._ignore_progress) == video

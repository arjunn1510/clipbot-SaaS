"""Golden-trace test for the whole pipeline.

Every external effect (yt-dlp, ffmpeg/ffprobe, Whisper, Gemini, edge-tts, music choice)
is replaced by a recorder. The ordered list of calls is compared with
fixtures/pipeline_trace.json, recorded from the code before the refactor.
Set UPDATE_GOLDEN=1 to re-record after an intended behaviour change.
"""

import json
import os
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

import clipbot.commentary
import clipbot.pipeline
import clipbot.transcribe
from clipbot.config import get_settings

FIXTURES = Path(__file__).parent / "fixtures"
GOLDEN = FIXTURES / "pipeline_trace.json"

# Job-status updates sent to the API, in order.
EXPECTED_PROGRESS = [
    ("download", "processing", 5),
    ("download", "completed", None),
    ("extract_audio", "processing", 15),
    ("extract_audio", "completed", None),
    ("transcribe", "processing", 30),
    ("transcribe", "completed", None),
    ("rank", "processing", 45),
    ("rank", "completed", None),
    # 3 reels x 4 steps, spread over 60-95%
    *zip(
        ["cut", "commentary", "tts", "mix"] * 3,
        ["processing"] * 12,
        [60, 62, 65, 68, 71, 74, 77, 80, 83, 86, 89, 92],
        strict=True,
    ),
    ("cut", "completed", None),
    ("commentary", "completed", None),
    ("tts", "completed", None),
    ("mix", "completed", None),
    ("finalize", "processing", 98),
    ("finalize", "completed", None),
]


def _norm(value: Any, root: Path) -> Any:
    if isinstance(value, (list, tuple)):
        return [_norm(v, root) for v in value]
    if isinstance(value, dict):
        return {k: _norm(v, root) for k, v in value.items()}
    if isinstance(value, Path):
        value = str(value)
    if isinstance(value, str):
        return value.replace(str(root), "<tmp>").replace("\\", "/")
    return value


@pytest.fixture
def trace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    events: list[Any] = []
    segments = json.loads((FIXTURES / "segments.json").read_text(encoding="utf-8"))

    for mode in ("hype", "dramatic"):
        (tmp_path / "music" / mode).mkdir(parents=True)
        for name in ("a.mp3", "b.mp3"):
            (tmp_path / "music" / mode / name).touch()

    def fake_run(cmd: list[str], **kwargs: Any) -> SimpleNamespace:
        events.append(["subprocess", cmd])
        return SimpleNamespace(stdout="900.0\n", returncode=0)

    class FakeYDL:
        def __init__(self, opts: dict[str, Any]) -> None:
            events.append(["yt_dlp_opts", opts])

        def __enter__(self) -> "FakeYDL":
            return self

        def __exit__(self, *exc: object) -> None:
            return None

        def download(self, urls: list[str]) -> None:
            events.append(["yt_dlp_download", urls])

    class FakeWhisper:
        def transcribe(self, audio: str) -> dict[str, Any]:
            events.append(["whisper", audio])
            return {"segments": segments}

    def fake_generate(model: str, contents: str) -> SimpleNamespace:
        events.append(["gemini", model, contents])
        return SimpleNamespace(text=f"  ```Commentary {len(events)}```  ")

    class FakeCommunicate:
        def __init__(self, text: str, voice: str) -> None:
            events.append(["tts", text, voice])

        async def save(self, path: str) -> None:
            events.append(["tts_save", path])

    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr("random.choice", lambda seq: sorted(seq)[0])
    monkeypatch.setattr("time.sleep", lambda s: None)
    monkeypatch.setattr("yt_dlp.YoutubeDL", FakeYDL)
    monkeypatch.setattr("edge_tts.Communicate", FakeCommunicate)
    monkeypatch.setenv("OUTPUT_DIR", str(tmp_path))
    monkeypatch.setenv("MUSIC_DIR", str(tmp_path / "music"))
    get_settings.cache_clear()
    monkeypatch.setattr(clipbot.transcribe, "get_model", lambda: FakeWhisper())
    fake_client = SimpleNamespace(models=SimpleNamespace(generate_content=fake_generate))
    monkeypatch.setattr(clipbot.commentary, "get_client", lambda: fake_client)

    def on_progress(stage: str, status: str, progress: int | None = None) -> None:
        progress_calls.append((stage, status, progress))

    progress_calls: list[tuple[str, str, int | None]] = []
    outputs = clipbot.pipeline.run_pipeline(
        job_id="job1", youtube_url="https://www.youtube.com/watch?v=abc", on_progress=on_progress
    )
    get_settings.cache_clear()
    events.append(["outputs", outputs])
    assert progress_calls == EXPECTED_PROGRESS
    return _norm(events, tmp_path)


def test_pipeline_trace_matches_golden(trace: list[Any]) -> None:
    if os.environ.get("UPDATE_GOLDEN"):
        GOLDEN.write_text(json.dumps(trace, indent=2), encoding="utf-8")
    expected = json.loads(GOLDEN.read_text(encoding="utf-8"))
    assert trace == expected

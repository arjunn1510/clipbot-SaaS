from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from clipbot import api


@pytest.fixture
def client() -> TestClient:
    api.jobs.clear()
    return TestClient(api.app)


def test_create_reel_runs_job_and_reports_completion(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    reel = tmp_path / "final_reel_1.mp4"
    reel.write_bytes(b"fake video")

    def fake_pipeline(job_id: str, youtube_url: str, on_progress: Any) -> list[Path]:
        on_progress("download", "processing", 5)
        on_progress("download", "completed")
        return [reel]

    monkeypatch.setattr(api, "run_pipeline", fake_pipeline)

    job_id = client.post("/create-reel", json={"url": "https://youtu.be/x"}).json()["job_id"]
    status = client.get(f"/status/{job_id}").json()

    assert status["status"] == "completed"
    assert status["progress"] == 100
    assert status["stages"]["download"] == "completed"
    assert status["stages"]["mix"] == "pending"
    assert status["files"] == [str(reel)]

    download = client.get(f"/download-reel/{job_id}/0")
    assert download.content == b"fake video"


def test_failed_job_exposes_error(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    def failing_pipeline(**kwargs: Any) -> list[Path]:
        raise ValueError("No goals detected in the video.")

    monkeypatch.setattr(api, "run_pipeline", failing_pipeline)
    job_id = client.post("/create-reel", json={"url": "https://youtu.be/x"}).json()["job_id"]

    status = client.get(f"/status/{job_id}").json()
    assert status["status"] == "failed"
    assert status["error"] == "No goals detected in the video."


def test_unknown_job_is_404(client: TestClient) -> None:
    assert client.get("/status/missing").status_code == 404
    assert client.get("/download-reel/missing/0").status_code == 404
    assert client.get("/download-all/missing").status_code == 404


def test_unfinished_job_is_409_and_bad_index_404(client: TestClient) -> None:
    api.jobs["running"] = api._new_job()
    assert client.get("/download-reel/running/0").status_code == 409
    assert client.get("/download-all/running").status_code == 409

    api.jobs["done"] = {**api._new_job(), "status": "completed", "files": []}
    assert client.get("/download-reel/done/0").status_code == 404


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/video.mp4",
        "file:///etc/passwd",
        "https://youtube.com.evil.com/watch?v=x",
        "http://169.254.169.254/latest/meta-data",
        "https://evil.com\\@youtube.com/watch?v=x",
        "https://user@youtube.com/watch?v=x",
        "https://youtube.com:8080/watch?v=x",
        "https://youtube.com/watch?v=x\nHost: evil.com",
        "https://youtube.com:abc/",
        "",
    ],
)
def test_non_youtube_urls_rejected(client: TestClient, url: str) -> None:
    response = client.post("/create-reel", json={"url": url})
    assert response.status_code == 422
    assert api.jobs == {}


def test_schemeless_youtube_url_is_normalised(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[str] = []

    def fake_pipeline(job_id: str, youtube_url: str, on_progress: Any) -> list[Path]:
        seen.append(youtube_url)
        return []

    monkeypatch.setattr(api, "run_pipeline", fake_pipeline)
    response = client.post("/create-reel", json={"url": " youtube.com/watch?v=abc "})
    assert response.status_code == 200
    assert seen == ["https://youtube.com/watch?v=abc"]


def test_download_all_builds_zip_once(client: TestClient, tmp_path: Path) -> None:
    reels = [tmp_path / "final_reel_1.mp4", tmp_path / "final_reel_2.mp4"]
    for reel in reels:
        reel.write_bytes(b"video")
    api.jobs["done"] = {**api._new_job(), "status": "completed", "files": [str(r) for r in reels]}

    first = client.get("/download-all/done")
    zip_path = tmp_path / "all_reels.zip"
    mtime = zip_path.stat().st_mtime_ns
    second = client.get("/download-all/done")

    assert first.status_code == second.status_code == 200
    assert first.content == second.content
    assert zip_path.stat().st_mtime_ns == mtime
    assert list(tmp_path.glob("*.tmp")) == []

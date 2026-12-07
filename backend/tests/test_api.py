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


def test_unknown_job(client: TestClient) -> None:
    assert client.get("/status/missing").json() == {"error": "Invalid job ID"}
    assert client.get("/download-reel/missing/0").json() == {"error": "Reels not ready"}

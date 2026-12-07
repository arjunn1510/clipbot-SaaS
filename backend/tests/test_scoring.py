import json
from pathlib import Path

from clipbot.pipeline import extract_context
from clipbot.scoring import compute_score, rank_segments

FIXTURES = Path(__file__).parent / "fixtures"


def test_rank_segments_matches_recorded_run(tmp_path: Path) -> None:
    """Ranking the transcript from a real run must reproduce that run's ranking."""
    out = tmp_path / "ranked.json"
    ranked = rank_segments(FIXTURES / "segments.json", out, 3)

    expected = json.loads((FIXTURES / "ranked_segments.json").read_text(encoding="utf-8"))
    assert ranked == expected
    assert json.loads(out.read_text(encoding="utf-8")) == expected


def test_rank_segments_enforces_min_gap(tmp_path: Path) -> None:
    segments = [
        {"start": 10.0, "end": 11.0, "text": "he scores!"},
        {"start": 50.0, "end": 51.0, "text": "goal"},
        {"start": 300.0, "end": 301.0, "text": "goal"},
    ]
    path = tmp_path / "segments.json"
    path.write_text(json.dumps(segments), encoding="utf-8")

    ranked = rank_segments(path, tmp_path / "out.json", max_goals=3, min_time_gap=180)

    assert [s["start"] for s in ranked] == [10.0, 300.0]
    assert [s["rank"] for s in ranked] == [1, 2]


def test_rank_segments_empty_when_nothing_scores(tmp_path: Path) -> None:
    path = tmp_path / "segments.json"
    path.write_text(json.dumps([{"start": 0, "end": 1, "text": "kick off"}]), encoding="utf-8")

    assert rank_segments(path, tmp_path / "out.json") == []


def test_negative_keyword_vetoes_segment() -> None:
    assert compute_score("He scores! But it's ruled out for offside") == 0


def test_score_weights() -> None:
    assert compute_score("he scores") == 12
    assert compute_score("goal") == 6
    assert compute_score("incredible") == 3
    assert compute_score("it is 2-1") == 8
    assert compute_score("2 nil") == 6
    assert compute_score("!!") == 4
    # Case-insensitive and additive: strong + medium("goal") + hype + scoreline + "!".
    assert compute_score("He Scores! Incredible goal, 2-1") == 12 + 6 + 3 + 8 + 2


def test_extract_context_window() -> None:
    segments = [
        {"start": 60.0, "text": "too early"},
        {"start": 70.0, "text": "build-up"},
        {"start": 100.0, "text": "shot"},
        {"start": 108.0, "text": "reaction"},
        {"start": 108.5, "text": "too late"},
    ]
    assert extract_context(segments, 100.0) == "build-up shot reaction"

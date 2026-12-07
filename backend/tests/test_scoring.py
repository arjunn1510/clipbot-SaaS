import json
from pathlib import Path

from clipbot.scoring import Segment, compute_score, extract_context, rank_segments

FIXTURES = Path(__file__).parent / "fixtures"


def test_rank_segments_matches_recorded_run() -> None:
    """Ranking the transcript from a real run must reproduce that run's ranking."""
    segments = json.loads((FIXTURES / "segments.json").read_text(encoding="utf-8"))
    expected = json.loads((FIXTURES / "ranked_segments.json").read_text(encoding="utf-8"))

    assert rank_segments(segments, max_goals=3, min_time_gap=180) == expected


def test_rank_segments_enforces_min_gap() -> None:
    segments: list[Segment] = [
        {"start": 10.0, "end": 11.0, "text": "he scores!"},
        {"start": 50.0, "end": 51.0, "text": "goal"},
        {"start": 300.0, "end": 301.0, "text": "goal"},
    ]
    ranked = rank_segments(segments, max_goals=3, min_time_gap=180)

    assert [s["start"] for s in ranked] == [10.0, 300.0]
    assert [s["rank"] for s in ranked] == [1, 2]


def test_rank_segments_respects_max_goals() -> None:
    segments: list[Segment] = [
        {"start": i * 200.0, "end": i * 200.0 + 1, "text": "goal"} for i in range(5)
    ]
    assert len(rank_segments(segments, max_goals=2, min_time_gap=180)) == 2


def test_rank_segments_empty_when_nothing_scores() -> None:
    segments: list[Segment] = [{"start": 0, "end": 1, "text": "kick off"}]
    assert rank_segments(segments, max_goals=3, min_time_gap=180) == []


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
    segments: list[Segment] = [
        {"start": 60.0, "end": 61.0, "text": "too early"},
        {"start": 70.0, "end": 71.0, "text": "build-up"},
        {"start": 100.0, "end": 101.0, "text": "shot"},
        {"start": 108.0, "end": 109.0, "text": "reaction"},
        {"start": 108.5, "end": 109.5, "text": "too late"},
    ]
    assert extract_context(segments, 100.0) == "build-up shot reaction"

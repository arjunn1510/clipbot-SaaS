"""Goal detection: keyword scoring of commentary transcript segments."""

import re
from typing import TypedDict


class Segment(TypedDict):
    start: float
    end: float
    text: str


class RankedSegment(TypedDict):
    rank: int
    start: float
    end: float
    event_type: str
    score: int
    context: str


STRONG_PHRASES = (
    "he scores",
    "she scores",
    "back of the net",
    "what a finish",
    "stunning goal",
    "absolute screamer",
    "what a strike",
    "finds the top corner",
)
MEDIUM_PHRASES = (
    "goal",
    "finds the net",
    "into the net",
    "equaliser",
    "equalizer",
    "puts them ahead",
    "opens the scoring",
    "doubles their lead",
    "makes it",
    "extends the lead",
)
HYPE_WORDS = (
    "incredible",
    "unbelievable",
    "sensational",
    "fantastic",
    "brilliant",
    "amazing",
    "extraordinary",
    "magnificent",
)
# Any of these means the moment did not count, so the segment is discarded outright.
NEGATIVE_PHRASES = ("offside", "ruled out", "disallowed", "no goal", "var check")

STRONG_WEIGHT = 12
MEDIUM_WEIGHT = 6
HYPE_WEIGHT = 3
SCORELINE_WEIGHT = 8  # "2-1", "3:0"
NIL_WEIGHT = 6  # "2 nil"
EXCLAMATION_WEIGHT = 2

SCORELINE_RE = re.compile(r"\b\d+\s?[-:]\s?\d+\b")
NIL_RE = re.compile(r"\b\d+\s?nil\b")


def compute_score(text: str) -> int:
    """Score how likely a transcript segment describes a goal. 0 means not a goal."""
    text = text.lower()
    if any(phrase in text for phrase in NEGATIVE_PHRASES):
        return 0

    score = STRONG_WEIGHT * sum(phrase in text for phrase in STRONG_PHRASES)
    score += MEDIUM_WEIGHT * sum(phrase in text for phrase in MEDIUM_PHRASES)
    score += HYPE_WEIGHT * sum(word in text for word in HYPE_WORDS)
    if SCORELINE_RE.search(text):
        score += SCORELINE_WEIGHT
    if NIL_RE.search(text):
        score += NIL_WEIGHT
    score += EXCLAMATION_WEIGHT * text.count("!")
    return score


def rank_segments(
    segments: list[Segment], max_goals: int, min_time_gap: float
) -> list[RankedSegment]:
    """Pick the highest-scoring segments, at least min_time_gap seconds apart.

    The gap stops a goal and its replays (commentators repeat themselves) from
    filling several slots. Ties keep transcript order, so the result is deterministic.
    """
    scored = [(compute_score(s["text"]), s) for s in segments]
    candidates = sorted((c for c in scored if c[0] > 0), key=lambda c: c[0], reverse=True)

    chosen: list[tuple[int, Segment]] = []
    for score, segment in candidates:
        if all(abs(segment["start"] - c["start"]) >= min_time_gap for _, c in chosen):
            chosen.append((score, segment))

    return [
        {
            "rank": i,
            "start": segment["start"],
            "end": segment["end"],
            "event_type": "goal",
            "score": score,
            "context": segment["text"],
        }
        for i, (score, segment) in enumerate(chosen[:max_goals], start=1)
    ]


def extract_context(
    segments: list[Segment], goal_start: float, before: float = 30, after: float = 8
) -> str:
    """Join the transcript text from `before` seconds before to `after` seconds after a goal."""
    return " ".join(
        s["text"] for s in segments if goal_start - before <= s["start"] <= goal_start + after
    ).strip()

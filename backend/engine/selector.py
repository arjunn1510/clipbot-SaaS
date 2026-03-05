import json
import logging
import re
from pathlib import Path
from typing import List


# --------------------------------------------------
# Scoring Engine
# --------------------------------------------------

def compute_score(text: str) -> int:
    text = text.lower()
    score = 0

    # Strong confirmed goal phrases
    strong_phrases = [
        "he scores",
        "she scores",
        "back of the net",
        "what a finish",
        "stunning goal",
        "absolute screamer",
        "what a strike",
        "finds the top corner",
    ]

    # Medium goal indicators
    medium_phrases = [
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
    ]

    # Emotional hype words
    hype_words = [
        "incredible",
        "unbelievable",
        "sensational",
        "fantastic",
        "brilliant",
        "amazing",
        "extraordinary",
        "magnificent",
    ]

    # Negative phrases (must filter)
    negative_keywords = [
        "offside",
        "ruled out",
        "disallowed",
        "no goal",
        "var check",
    ]

    # Immediate reject
    if any(word in text for word in negative_keywords):
        return 0

    # Strong phrases = high weight
    for phrase in strong_phrases:
        if phrase in text:
            score += 12

    # Medium phrases
    for phrase in medium_phrases:
        if phrase in text:
            score += 6

    # Hype tone boost
    for word in hype_words:
        if word in text:
            score += 3

    # Scoreline pattern detection (e.g., 2-1, 3:0)
    if re.search(r"\b\d+\s?[-:]\s?\d+\b", text):
        score += 8

    # "2 nil" pattern
    if re.search(r"\b\d+\s?nil\b", text):
        score += 6

    # Exclamation excitement boost
    score += text.count("!") * 2

    return score


# --------------------------------------------------
# Goal Ranking Function
# --------------------------------------------------

def rank_segments(
    segments_path: Path,
    output_path: Path,
    max_goals: int = 3,
    min_time_gap: int = 180
) -> List[dict]:
    """
    Deterministically ranks goal segments.
    Returns top ranked segments.
    """

    with open(segments_path, "r", encoding="utf-8") as f:
        segments = json.load(f)

    candidates = []

    # Score all segments
    for segment in segments:
        score = compute_score(segment["text"])

        if score > 0:
            segment["local_score"] = score
            candidates.append(segment)

    # Sort by score descending
    candidates.sort(key=lambda x: x["local_score"], reverse=True)

    # --------------------------------------------------
    # 20 Second Gap Rule (Avoid duplicates/replays)
    # --------------------------------------------------

    filtered = []

    for segment in candidates:
        if not filtered:
            filtered.append(segment)
            continue

        too_close = False

        for chosen in filtered:
            if abs(segment["start"] - chosen["start"]) < min_time_gap:
                too_close = True
                break

        if not too_close:
            filtered.append(segment)

    top_segments = filtered[:max_goals]

    ranked_segments = []

    for i, segment in enumerate(top_segments):
        ranked_segments.append({
            "rank": i + 1,
            "start": segment["start"],
            "end": segment["end"],
            "event_type": "goal",
            "score": segment["local_score"],
            "context": segment["text"]
        })

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(ranked_segments, f, indent=2)

    logging.info(f"✅ {len(ranked_segments)} goals selected (deterministic scoring)")

    return ranked_segments

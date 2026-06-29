"""Lightweight, pause-based speaker turn attribution.

True speaker diarization needs acoustic features (voice embeddings) and a GPU.
Without audio-level access here, we use an honest, transcript-only heuristic:
a turn boundary is hypothesized when the silence between two cues exceeds a
threshold, optionally combined with conversational cues (a cue ending in a
question often precedes a speaker change). Speakers then alternate across turn
boundaries.

This is explicitly an approximation -- it labels *turns*, not verified speaker
identities -- but it is useful for interview/podcast subtitles and is clearly
documented as heuristic. The interface is designed so an acoustic diarizer can be
dropped in later by replacing ``diarize``.
"""
from __future__ import annotations

from .cues import Cue


def diarize(cues: list[Cue], *, turn_gap: float = 0.9, num_speakers: int = 2,
            question_boundary: bool = True) -> list[Cue]:
    """Attribute a speaker label to each cue using pause-based turn detection.

    Mutates and returns the cues with ``speaker`` set to "Speaker 1", "Speaker 2",
    ... cycling through ``num_speakers`` at each detected turn boundary.
    """
    if not cues:
        return cues

    speaker_idx = 0
    cues[0].speaker = _label(speaker_idx)

    for i in range(1, len(cues)):
        prev, cur = cues[i - 1], cues[i]
        gap = cur.start - prev.end
        prev_is_question = prev.text.rstrip().endswith(("?", "？"))

        is_turn = gap >= turn_gap or (question_boundary and prev_is_question and gap > 0.3)
        if is_turn:
            speaker_idx = (speaker_idx + 1) % max(1, num_speakers)
        cur.speaker = _label(speaker_idx)

    return cues


def _label(idx: int) -> str:
    return f"Speaker {idx + 1}"


def turn_count(cues: list[Cue]) -> int:
    """Number of speaker turns (label changes) in a cue list."""
    turns = 0
    for i in range(1, len(cues)):
        if cues[i].speaker != cues[i - 1].speaker:
            turns += 1
    return turns

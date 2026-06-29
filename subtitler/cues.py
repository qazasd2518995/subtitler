"""Segment a word stream into readable subtitle cues.

Good subtitles are not just "the transcript with timestamps". Each cue must be
short enough to read, not span too long, and break at natural pauses rather than
mid-thought. We segment greedily under three constraints, flushing the current
cue when any is exceeded:

  * max characters per cue (readability),
  * max duration per cue,
  * a pause gap to the next word longer than a threshold (sentence/clause break).

We also prefer to end a cue at sentence punctuation when we're already near the
limit, so cues align with clause boundaries.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .transcribe import Word


@dataclass
class Cue:
    index: int
    start: float
    end: float
    text: str
    words: list[Word] = field(default_factory=list)
    speaker: str | None = None

    @property
    def duration(self) -> float:
        return self.end - self.start


_SENTENCE_END = (".", "!", "?", "。", "！", "？")


def build_cues(words: list[Word], *, max_chars: int = 84, max_duration: float = 6.0,
               pause_gap: float = 0.7) -> list[Cue]:
    """Group words into subtitle cues under readability constraints."""
    cues: list[Cue] = []
    current: list[Word] = []

    def flush() -> None:
        if not current:
            return
        text = " ".join(w.text for w in current).strip()
        cues.append(Cue(
            index=len(cues) + 1,
            start=current[0].start,
            end=current[-1].end,
            text=text,
            words=list(current),
        ))
        current.clear()

    for i, w in enumerate(words):
        # Would adding this word overflow the current (non-empty) cue's budget?
        # If so, close the cue first so no single cue exceeds the limits.
        if current:
            proj_len = sum(len(x.text) + 1 for x in current) + len(w.text) + 1
            proj_dur = w.end - current[0].start
            if proj_len > max_chars or proj_dur > max_duration:
                flush()

        current.append(w)
        text_len = sum(len(x.text) + 1 for x in current)

        # gap to the next word (pause) and clause boundaries close a cue *after* w
        gap = (words[i + 1].start - w.end) if i + 1 < len(words) else 0.0
        ends_sentence = w.text.endswith(_SENTENCE_END)
        if gap >= pause_gap or (ends_sentence and text_len >= max_chars * 0.5):
            flush()

    flush()
    return cues


def wrap_two_lines(text: str, max_line: int = 42) -> str:
    """Wrap a cue's text onto at most two balanced lines (subtitle convention)."""
    if len(text) <= max_line:
        return text
    words = text.split()
    # find a split point near the middle that keeps both lines under max_line
    best, best_diff = None, 10**9
    for i in range(1, len(words)):
        a = " ".join(words[:i])
        b = " ".join(words[i:])
        if len(a) <= max_line and len(b) <= max_line:
            diff = abs(len(a) - len(b))
            if diff < best_diff:
                best, best_diff = (a, b), diff
    if best:
        return f"{best[0]}\n{best[1]}"
    return text  # can't split nicely; leave as one line

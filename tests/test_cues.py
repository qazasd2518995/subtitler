"""Cue segmentation tests (offline)."""
from subtitler.transcribe import Word
from subtitler.cues import build_cues, wrap_two_lines


def _words(spec):
    """spec: list of (text, start, end)"""
    return [Word(t, s, e) for t, s, e in spec]


def test_pause_breaks_a_cue():
    # two words, then a 1s pause, then two more -> two cues
    words = _words([("hello", 0.0, 0.4), ("there", 0.4, 0.8),
                    ("general", 2.0, 2.4), ("kenobi", 2.4, 2.8)])
    cues = build_cues(words, pause_gap=0.7)
    assert len(cues) == 2
    assert cues[0].text == "hello there"
    assert cues[1].text == "general kenobi"


def test_max_duration_breaks_a_cue():
    # a long continuous run with no pause must still break on duration
    words = _words([(f"w{i}", i * 1.0, i * 1.0 + 0.9) for i in range(10)])
    cues = build_cues(words, max_chars=10_000, max_duration=4.0, pause_gap=10.0)
    assert len(cues) >= 2
    assert all(c.duration <= 4.5 for c in cues)


def test_max_chars_breaks_a_cue():
    words = _words([("word", i * 0.3, i * 0.3 + 0.25) for i in range(20)])
    cues = build_cues(words, max_chars=30, max_duration=100, pause_gap=10)
    assert len(cues) >= 2
    assert all(len(c.text) <= 40 for c in cues)


def test_cue_times_track_words():
    words = _words([("a", 1.0, 1.2), ("b", 1.2, 1.5)])
    cues = build_cues(words)
    assert cues[0].start == 1.0
    assert cues[0].end == 1.5


def test_wrap_two_lines_balances():
    text = "this is a fairly long subtitle line that should wrap onto two balanced lines"
    wrapped = wrap_two_lines(text, max_line=42)
    assert "\n" in wrapped
    a, b = wrapped.split("\n")
    assert len(a) <= 42 and len(b) <= 42


def test_short_text_not_wrapped():
    assert wrap_two_lines("short", max_line=42) == "short"

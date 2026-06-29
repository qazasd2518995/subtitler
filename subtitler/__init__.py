"""subtitler -- word-accurate subtitles with speaker turns, from audio.

Transcribes audio with Whisper at word-level timestamp granularity, segments the
word stream into readable subtitle cues (bounded by length and pause), attributes
a speaker label to each cue with a lightweight pause-based diarization heuristic,
and renders SRT or WebVTT.

Public API:
    from subtitler import transcribe_words, build_cues, diarize, to_srt, to_vtt
"""
from .transcribe import transcribe_words, Word
from .cues import build_cues, Cue
from .diarize import diarize
from .render import to_srt, to_vtt

__all__ = [
    "transcribe_words",
    "Word",
    "build_cues",
    "Cue",
    "diarize",
    "to_srt",
    "to_vtt",
]
__version__ = "0.1.0"

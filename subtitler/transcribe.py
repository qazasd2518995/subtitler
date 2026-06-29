"""Word-level transcription via Groq Whisper.

Subtitles need precise timing, so we request word-level timestamp granularity:
each word comes back with a start and end time. Everything downstream (cue
segmentation, diarization, rendering) operates on this word stream.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import requests

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover
    pass

GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
ASR_MODEL = os.getenv("SUBTITLER_ASR_MODEL", "whisper-large-v3")


@dataclass
class Word:
    text: str
    start: float
    end: float

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


def _api_key() -> str:
    key = os.getenv("GROQ_API_KEY", "")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not set. Copy .env.example to .env and add your key.")
    return key


def transcribe_words(audio_path: str | Path, *, language: str | None = None) -> list[Word]:
    """Transcribe an audio file and return a list of timestamped words."""
    audio_path = Path(audio_path)
    if not audio_path.exists():
        raise FileNotFoundError(audio_path)

    data = [
        ("model", (None, ASR_MODEL)),
        ("response_format", (None, "verbose_json")),
        ("timestamp_granularities[]", (None, "word")),
    ]
    if language:
        data.append(("language", (None, language)))

    with audio_path.open("rb") as fh:
        resp = requests.post(
            f"{GROQ_BASE_URL}/audio/transcriptions",
            headers={"Authorization": f"Bearer {_api_key()}"},
            files=[("file", (audio_path.name, fh)), *data],
            timeout=300,
        )
    resp.raise_for_status()
    payload = resp.json()
    return [
        Word(text=w.get("word", "").strip(), start=float(w.get("start", 0.0)),
             end=float(w.get("end", 0.0)))
        for w in (payload.get("words") or [])
        if w.get("word", "").strip()
    ]

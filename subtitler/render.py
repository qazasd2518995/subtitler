"""Render cues to SRT and WebVTT subtitle formats."""
from __future__ import annotations

from .cues import Cue, wrap_two_lines


def _ts_srt(seconds: float) -> str:
    """SRT timestamp: HH:MM:SS,mmm"""
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _ts_vtt(seconds: float) -> str:
    """WebVTT timestamp: HH:MM:SS.mmm"""
    return _ts_srt(seconds).replace(",", ".")


def _cue_text(cue: Cue, *, speakers: bool) -> str:
    body = wrap_two_lines(cue.text)
    if speakers and cue.speaker:
        return f"[{cue.speaker}] {body}"
    return body


def to_srt(cues: list[Cue], *, speakers: bool = True) -> str:
    blocks = []
    for cue in cues:
        blocks.append(
            f"{cue.index}\n"
            f"{_ts_srt(cue.start)} --> {_ts_srt(cue.end)}\n"
            f"{_cue_text(cue, speakers=speakers)}\n"
        )
    return "\n".join(blocks)


def to_vtt(cues: list[Cue], *, speakers: bool = True) -> str:
    lines = ["WEBVTT", ""]
    for cue in cues:
        lines.append(f"{cue.index}")
        lines.append(f"{_ts_vtt(cue.start)} --> {_ts_vtt(cue.end)}")
        lines.append(_cue_text(cue, speakers=speakers))
        lines.append("")
    return "\n".join(lines)

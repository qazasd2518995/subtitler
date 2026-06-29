"""Diarization + SRT/VTT rendering tests (offline)."""
from subtitler.cues import Cue
from subtitler.diarize import diarize, turn_count
from subtitler.render import to_srt, to_vtt


def _cues(spans):
    """spans: list of (start, end, text)"""
    return [Cue(index=i + 1, start=s, end=e, text=t) for i, (s, e, t) in enumerate(spans)]


def test_diarize_alternates_on_long_pause():
    cues = _cues([(0.0, 1.0, "Hi how are you?"),
                  (2.5, 3.5, "I am well thanks.")])  # 1.5s gap -> turn
    diarize(cues, turn_gap=0.9)
    assert cues[0].speaker == "Speaker 1"
    assert cues[1].speaker == "Speaker 2"
    assert turn_count(cues) == 1


def test_diarize_keeps_speaker_when_continuous():
    cues = _cues([(0.0, 1.0, "first part"),
                  (1.1, 2.0, "same speaker continuing")])  # 0.1s gap -> same
    diarize(cues, turn_gap=0.9)
    assert cues[0].speaker == cues[1].speaker
    assert turn_count(cues) == 0


def test_srt_format():
    cues = _cues([(0.0, 1.5, "Hello world")])
    cues[0].speaker = "Speaker 1"
    srt = to_srt(cues, speakers=True)
    assert "1\n" in srt
    assert "00:00:00,000 --> 00:00:01,500" in srt
    assert "[Speaker 1] Hello world" in srt


def test_vtt_format():
    cues = _cues([(0.0, 1.5, "Hello world")])
    vtt = to_vtt(cues, speakers=False)
    assert vtt.startswith("WEBVTT")
    assert "00:00:00.000 --> 00:00:01.500" in vtt
    assert "Hello world" in vtt


def test_srt_timestamp_hours():
    cues = _cues([(3661.5, 3662.0, "late cue")])  # 1h 1m 1.5s
    srt = to_srt(cues, speakers=False)
    assert "01:01:01,500" in srt

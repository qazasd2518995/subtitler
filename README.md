# subtitler

[![CI](https://github.com/qazasd2518995/subtitler/actions/workflows/ci.yml/badge.svg)](https://github.com/qazasd2518995/subtitler/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

Word-accurate subtitles with speaker turns, generated from audio. subtitler
transcribes with Whisper at word-level timestamp granularity, segments the word
stream into readable cues, attributes a speaker label to each cue, and renders
SRT or WebVTT.

The difference from "Whisper plus timestamps" is the subtitle craft: cues are
bounded by reading length and duration, broken at natural pauses and clause
boundaries, wrapped onto two balanced lines, and tagged with speaker turns.

## Example

```bash
subtitler samples/dialogue.wav --format srt
```

```srt
1
00:00:00,000 --> 00:00:02,520
[Speaker 1] So tell me, what is forced alignment?

2
00:00:03,800 --> 00:00:06,920
[Speaker 2] It maps each spoken word to
its exact time in the audio.
```

The 1.5-second pause between turns is detected as a speaker change; the second
cue wraps onto two balanced lines automatically.

## How it works

```
  audio
    |
    v
  Whisper (word-level timestamps)      each word: text, start, end
    |
    v
  cue segmentation                     greedy, bounded by max-chars,
    |                                  max-duration, and pause gaps;
    |                                  prefers clause boundaries
    v
  diarization (pause-based)            speaker turns from inter-cue silence
    |
    v
  SRT / WebVTT render                  two-line wrapping, speaker labels
```

### Cue segmentation

Subtitles must be readable, so cues are closed when adding the next word would
exceed the character or duration budget, and at pauses or sentence punctuation.
This keeps each cue short and aligned to clause boundaries rather than cutting
mid-thought.

### Diarization (honest scope)

True speaker diarization needs acoustic voice embeddings. Without audio-level
access, subtitler uses a transcript-only heuristic: a speaker turn is hypothesized
when the silence between cues exceeds a threshold (and a question often precedes a
turn). It labels *turns*, not verified identities — useful for interviews and
podcasts, and clearly documented as an approximation. The interface is built so an
acoustic diarizer can be dropped in by replacing one function.

## Installation

```bash
git clone https://github.com/qazasd2518995/subtitler.git
cd subtitler

python -m venv venv && source venv/bin/activate
pip install -e .

cp .env.example .env        # add your Groq key (https://console.groq.com/keys)
```

## Usage

```bash
# SRT with speaker labels
subtitler interview.wav -o interview.srt

# WebVTT, no speakers, custom cue limits
subtitler talk.mp3 --format vtt --no-speakers --max-chars 70 --max-duration 5 -o talk.vtt

# force a language and a known speaker count
subtitler panel.wav --language en --speakers 3
```

### Library

```python
from subtitler import transcribe_words, build_cues, diarize, to_srt

words = transcribe_words("interview.wav")
cues = build_cues(words, max_chars=84, pause_gap=0.7)
diarize(cues, num_speakers=2)
print(to_srt(cues))
```

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | — | required |
| `SUBTITLER_ASR_MODEL` | `whisper-large-v3` | use `…-v3-turbo` for speed |

| Flag | Default | Purpose |
|---|---|---|
| `--max-chars` | 84 | max characters per cue |
| `--max-duration` | 6.0 | max seconds per cue |
| `--pause-gap` | 0.7 | pause (s) that breaks a cue |
| `--speakers` | 2 | speakers to cycle through |

## Testing

```bash
pip install -e . pytest
pytest -q     # 11 tests, fully offline (the word stream is synthetic)
```

Tests cover cue segmentation under each constraint (chars, duration, pause),
two-line wrapping, pause-based turn detection, and SRT/WebVTT timestamp
formatting.

## Project layout

```
subtitler/
  transcribe.py  Whisper word-level transcription
  cues.py        word stream -> readable, bounded cues + two-line wrapping
  diarize.py     pause-based speaker-turn attribution
  render.py      SRT and WebVTT rendering
  cli.py         subtitler <audio> --format srt|vtt
tests/           offline tests
samples/         a short interview and a two-speaker dialogue
```

## License

MIT

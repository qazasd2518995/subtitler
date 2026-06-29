"""subtitler command-line interface.

    # generate SRT subtitles with speaker labels
    subtitler interview.wav -o interview.srt

    # WebVTT, no speaker labels, custom cue length
    subtitler talk.mp3 --format vtt --no-speakers --max-chars 70 -o talk.vtt
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .cues import build_cues
from .diarize import diarize, turn_count
from .render import to_srt, to_vtt
from .transcribe import transcribe_words


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="subtitler",
                                description="Word-accurate subtitles with speaker turns, from audio (Whisper).")
    p.add_argument("audio")
    p.add_argument("-o", "--output", help="write subtitles here (default: stdout)")
    p.add_argument("--format", choices=["srt", "vtt"], default="srt")
    p.add_argument("--language", help="ISO code to skip auto-detection")
    p.add_argument("--max-chars", type=int, default=84, help="max characters per cue")
    p.add_argument("--max-duration", type=float, default=6.0, help="max seconds per cue")
    p.add_argument("--pause-gap", type=float, default=0.7, help="pause (s) that breaks a cue")
    p.add_argument("--no-speakers", action="store_true", help="disable speaker diarization")
    p.add_argument("--speakers", type=int, default=2, help="number of speakers to cycle through")
    p.add_argument("--version", action="version", version=f"subtitler {__version__}")
    args = p.parse_args(argv)

    if not Path(args.audio).exists():
        print(f"Error: file not found: {args.audio}", file=sys.stderr)
        return 1

    print(f"Transcribing {args.audio} ...", file=sys.stderr)
    words = transcribe_words(args.audio, language=args.language)
    if not words:
        print("Error: no words transcribed (empty or unsupported audio).", file=sys.stderr)
        return 1

    cues = build_cues(words, max_chars=args.max_chars, max_duration=args.max_duration,
                      pause_gap=args.pause_gap)
    if not args.no_speakers:
        diarize(cues, num_speakers=args.speakers)
        print(f"  {len(cues)} cues, {turn_count(cues)} speaker turns", file=sys.stderr)

    render = to_vtt if args.format == "vtt" else to_srt
    out = render(cues, speakers=not args.no_speakers)

    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"Wrote {len(cues)} cues to {args.output}", file=sys.stderr)
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

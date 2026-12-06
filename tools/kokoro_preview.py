#!/usr/bin/env python3
"""Generate a short Kokoro Spanish voice audition without touching the app runtime.

The optional Kokoro dependencies and model weights are loaded only when this
script is run. Output goes to the OS temporary directory unless --output is set.
"""
from __future__ import annotations

import argparse
import json
import re
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOICE_IDS = ("em_alex", "em_santa", "ef_dora")


def first_sentences(text: str, count: int = 2) -> str:
    """Match the lesson player's sentence splitting and cap the audition length."""
    parts = [part.strip() for part in re.findall(r"[^.!?]+[.!?]*", text or "") if part.strip()]
    return " ".join(parts[: max(1, count)])


def lesson_sample(module: int, lesson: int, sentence_count: int) -> str:
    if module < 1 or lesson < 1:
        raise ValueError("Module and lesson numbers must be positive.")
    path = ROOT / "app" / "content" / f"m{module:02d}" / f"l{lesson:02d}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    steps = data.get("steps") or []
    if not steps or not steps[0].get("say"):
        raise ValueError(f"No narration found in {path.relative_to(ROOT)}")
    return first_sentences(steps[0]["say"], sentence_count)


def generate(text: str, voice: str, destination: Path) -> Path:
    # Optional imports ensure the production application never imports Kokoro.
    try:
        import numpy as np
        import soundfile as sf
        from kokoro import KPipeline
    except ImportError as exc:
        raise SystemExit(
            "Kokoro preview dependencies are missing. Install only in a separate "
            "virtual environment with tools/requirements-kokoro-preview.txt."
        ) from exc

    pipeline = KPipeline(lang_code="e")
    chunks = [audio for _, _, audio in pipeline(text, voice=voice)]
    if not chunks:
        raise RuntimeError("Kokoro returned no audio; no file was written.")
    audio = np.concatenate(chunks) if len(chunks) > 1 else chunks[0]
    destination.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(destination), audio, 24000, subtype="PCM_16")
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", type=int, default=1)
    parser.add_argument("--lesson", type=int, default=1)
    parser.add_argument("--voice", choices=VOICE_IDS, default="em_alex")
    parser.add_argument("--sentences", type=int, default=2, help="Short audition length; default: 2")
    parser.add_argument("--output", type=Path, help="Optional WAV path; default: OS temp directory")
    args = parser.parse_args()

    text = lesson_sample(args.module, args.lesson, args.sentences)
    output = args.output or (
        Path(tempfile.gettempdir()) / f"aula-kokoro-m{args.module:02d}-l{args.lesson:02d}-{args.voice}.wav"
    )
    result = generate(text, args.voice, output)
    print(f"Voice: {args.voice}\nText: {text}\nWAV: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

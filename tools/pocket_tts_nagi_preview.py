#!/usr/bin/env python3
"""Generate a local Spanish Pocket TTS audition conditioned on a voice sample.

This optional tool is separate from the web app and only reads local files. It
never uploads the reference audio or lesson text to a voice service.
"""
from __future__ import annotations

import argparse
import tempfile
from pathlib import Path

from kokoro_preview import lesson_sample


def generate(text: str, reference_audio: Path, destination: Path) -> Path:
    if not reference_audio.is_file():
        raise SystemExit(f"Reference audio not found: {reference_audio}")

    # Keep model dependencies optional; nothing is imported by the production app.
    try:
        from pocket_tts import TTSModel
        from scipy.io.wavfile import write as write_wav
    except ImportError as exc:
        raise SystemExit(
            "Pocket TTS preview dependencies are missing. See "
            "tools/POCKET_TTS_NAGI.md for isolated installation instructions."
        ) from exc

    model = TTSModel.load_model(language="spanish")
    voice_state = model.get_state_for_audio_prompt(str(reference_audio))
    audio = model.generate_audio(voice_state, text)

    destination.parent.mkdir(parents=True, exist_ok=True)
    write_wav(str(destination), model.sample_rate, audio.detach().cpu().numpy())
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--voice-audio",
        type=Path,
        required=True,
        help="Local reference file (WAV or MP3); it is not uploaded.",
    )
    parser.add_argument("--module", type=int, default=1)
    parser.add_argument("--lesson", type=int, default=1)
    parser.add_argument("--sentences", type=int, default=2)
    parser.add_argument(
        "--output",
        type=Path,
        help="WAV output path; defaults to the OS temporary directory.",
    )
    args = parser.parse_args()

    text = lesson_sample(args.module, args.lesson, args.sentences)
    output = args.output or (
        Path(tempfile.gettempdir())
        / f"aula-pocket-nagi-m{args.module:02d}-l{args.lesson:02d}.wav"
    )
    result = generate(text, args.voice_audio, output)
    print(f"Reference: {args.voice_audio}\nText: {text}\nWAV: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

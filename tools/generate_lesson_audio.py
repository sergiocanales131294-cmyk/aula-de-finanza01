#!/usr/bin/env python3
"""Generate private, per-step Spanish MP3s from a lesson JSON and NAGI sample."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson-json", required=True, type=Path)
    parser.add_argument("--voice-audio", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    if not args.lesson_json.is_file() or not args.voice_audio.is_file():
        raise SystemExit("Lesson JSON or NAGI reference file is missing.")
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is required to compress the generated lesson audio.")

    try:
        lesson = json.loads(args.lesson_json.read_text(encoding="utf-8"))
        steps = lesson["steps"]
        texts = [str(step["say"]).strip() for step in steps]
        if not texts or any(not text for text in texts):
            raise ValueError("Each lesson step must include narration text.")
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f"Invalid lesson JSON: {exc}") from exc

    try:
        import numpy as np
        from scipy.io.wavfile import write as write_wav
        from pocket_tts import TTSModel
    except ImportError as exc:
        raise SystemExit("Install tools/requirements-pocket-tts-preview.txt first.") from exc

    args.output_dir.mkdir(parents=True, exist_ok=True)
    model = TTSModel.load_model(language="spanish")
    voice_state = model.get_state_for_audio_prompt(str(args.voice_audio))

    with tempfile.TemporaryDirectory(prefix="aula-tts-") as temp_dir:
        temp = Path(temp_dir)
        for index, text in enumerate(texts, start=1):
            generated = model.generate_audio(voice_state, text)
            samples = generated.detach().cpu().numpy()
            wav_path = temp / f"step{index:02d}.wav"
            mp3_path = args.output_dir / f"step{index:02d}.mp3"
            write_wav(str(wav_path), model.sample_rate, samples)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(wav_path), "-ac", "1", "-ar", "24000",
                    "-codec:a", "libmp3lame", "-b:a", "64k", str(mp3_path),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            del generated, samples

    print(f"Generated {len(texts)} step audio files in {args.output_dir}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

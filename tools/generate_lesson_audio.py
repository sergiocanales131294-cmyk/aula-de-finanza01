#!/usr/bin/env python3
"""Generate Spanish MP3 clips per spoken sentence, conditioned on DIO's sample."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def split_sentences(text: str) -> list[str]:
    """Split at sentence and clause punctuation, matching the player's captions."""
    return [part.strip() for part in re.findall(r"[^,.!?;]+[,;.!?]*", text) if part.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson-json", required=True, type=Path)
    parser.add_argument("--voice-audio", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()

    if not args.lesson_json.is_file() or not args.voice_audio.is_file():
        raise SystemExit("Lesson JSON or DIO reference file is missing.")
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is required to compress the generated lesson audio.")

    try:
        lesson = json.loads(args.lesson_json.read_text(encoding="utf-8"))
        steps = lesson["steps"]
        if not isinstance(steps, list) or not steps:
            raise ValueError("Lesson must contain at least one step.")
        phrases: list[tuple[int, int, str]] = []
        for step_index, step in enumerate(steps, start=1):
            if not isinstance(step, dict):
                raise ValueError(f"Step {step_index} must be an object.")
            text = str(step.get("say", "")).strip()
            sentences = split_sentences(text)
            if not sentences:
                raise ValueError(f"Step {step_index} has no narration sentences.")
            phrases.extend((step_index, phrase_index, sentence)
                           for phrase_index, sentence in enumerate(sentences, start=1))
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f"Invalid lesson JSON: {exc}") from exc

    try:
        from scipy.io.wavfile import write as write_wav
        from pocket_tts import TTSModel
    except ImportError as exc:
        raise SystemExit("Install tools/requirements-pocket-tts-preview.txt first.") from exc

    args.output_dir.mkdir(parents=True, exist_ok=True)
    model = TTSModel.load_model(language="spanish")
    voice_state = model.get_state_for_audio_prompt(str(args.voice_audio))

    with tempfile.TemporaryDirectory(prefix="aula-tts-") as temp_dir:
        temp = Path(temp_dir)
        for step_index, phrase_index, text in phrases:
            generated = model.generate_audio(voice_state, text)
            samples = generated.detach().cpu().numpy()
            wav_path = temp / f"step{step_index:02d}_phrase{phrase_index:02d}.wav"
            mp3_path = args.output_dir / f"step{step_index:02d}_phrase{phrase_index:02d}.mp3"
            write_wav(str(wav_path), model.sample_rate, samples)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-i", str(wav_path), "-ac", "1",
                    "-af", "asetrate=25400,aresample=24000,atempo=0.9449,highpass=f=90,equalizer=f=220:t=q:w=1:g=-3,adelay=100:all=1,apad=pad_dur=0.25",
                    "-ar", "24000", "-codec:a", "libmp3lame", "-b:a", "64k", str(mp3_path),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
            )
            del generated, samples

    print(f"Generated {len(phrases)} sentence audio clips across {len(steps)} steps in {args.output_dir}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

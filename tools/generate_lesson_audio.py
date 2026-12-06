#!/usr/bin/env python3
"""Generate DIO-cloned Spanish MP3 clips per complete narration sentence."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

DIO_REFERENCE_TRANSCRIPT = (
    "Bienvenido al módulo uno, Finanzas personales. "
    "En esta primera clase vamos a construir la base sobre la que se apoya todo el curso. "
    "Más adelante hablaremos de inversiones, de negocios digitales, de sociedades y de impuestos, "
    "pero nada de eso funciona si no entiendes cómo se mueve tu dinero todos los días."
)
MODEL_ID = "Qwen/Qwen3-TTS-12Hz-0.6B-Base"


def split_sentences(text: str) -> list[str]:
    """Keep generated clips aligned with the exact sentence captions in the player."""
    return [part.strip() for part in re.findall(r"[^.!?]+[.!?]*", text) if part.strip()]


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
            sentences = split_sentences(str(step.get("say", "")).strip())
            if not sentences:
                raise ValueError(f"Step {step_index} has no narration sentences.")
            phrases.extend((step_index, phrase_index, sentence)
                           for phrase_index, sentence in enumerate(sentences, start=1))
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f"Invalid lesson JSON: {exc}") from exc

    try:
        import soundfile as sf
        import torch
        from qwen_tts import Qwen3TTSModel
    except ImportError as exc:
        raise SystemExit("Install tools/requirements-qwen-tts.txt first.") from exc

    args.output_dir.mkdir(parents=True, exist_ok=True)
    model = Qwen3TTSModel.from_pretrained(
        MODEL_ID,
        device_map="cpu",
        dtype=torch.float32,
    )
    voice_prompt = model.create_voice_clone_prompt(
        ref_audio=str(args.voice_audio),
        ref_text=DIO_REFERENCE_TRANSCRIPT,
        x_vector_only_mode=False,
    )

    with tempfile.TemporaryDirectory(prefix="aula-qwen-tts-") as temp_dir:
        temp = Path(temp_dir)
        for step_index, phrase_index, text in phrases:
            waveforms, sample_rate = model.generate_voice_clone(
                text=text,
                language="Spanish",
                voice_clone_prompt=voice_prompt,
            )
            wav_path = temp / f"step{step_index:02d}_phrase{phrase_index:02d}.wav"
            mp3_path = args.output_dir / f"step{step_index:02d}_phrase{phrase_index:02d}.mp3"
            sf.write(str(wav_path), waveforms[0], sample_rate)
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
            del waveforms

    print(f"Generated {len(phrases)} Qwen/DIO sentence clips across {len(steps)} steps in {args.output_dir}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

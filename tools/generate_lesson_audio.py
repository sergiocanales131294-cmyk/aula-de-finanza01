#!/usr/bin/env python3
"""Generate DIO-cloned Spanish MP3 clips per complete narration sentence."""
from __future__ import annotations

import argparse
import json
import os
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


def batches(items: list[tuple[int, int, str]], size: int):
    """Group short sentences so CPU inference shares model-call overhead."""
    if size < 1:
        raise ValueError("Batch size must be at least one.")
    for start in range(0, len(items), size):
        yield items[start:start + size]


def token_budget(text: str) -> int:
    """Bound worst-case autoregressive decoding without clipping ordinary speech."""
    word_count = max(1, len(text.split()))
    return min(1024, max(192, word_count * 32))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson-json", required=True, type=Path)
    parser.add_argument("--voice-audio", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--batch-size", type=int, default=2)
    args = parser.parse_args()
    if args.batch_size < 1:
        raise SystemExit("--batch-size must be at least one.")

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
    cpu_threads = max(1, min(4, os.cpu_count() or 1))
    torch.set_num_threads(cpu_threads)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass
    print(
        f"Loading {MODEL_ID} on CPU; {len(phrases)} sentence clips in "
        f"{(len(phrases) + args.batch_size - 1) // args.batch_size} batches of up to {args.batch_size}.",
        flush=True,
    )
    model = Qwen3TTSModel.from_pretrained(
        MODEL_ID,
        device_map="cpu",
        dtype=torch.float32,
    )
    print("Qwen model loaded; preparing the DIO voice reference.", flush=True)
    voice_prompt = model.create_voice_clone_prompt(
        ref_audio=str(args.voice_audio),
        ref_text=DIO_REFERENCE_TRANSCRIPT,
        x_vector_only_mode=False,
    )

    batch_list = list(batches(phrases, args.batch_size))
    with tempfile.TemporaryDirectory(prefix="aula-qwen-tts-") as temp_dir:
        temp = Path(temp_dir)
        for batch_number, batch in enumerate(batch_list, start=1):
            max_tokens = max(token_budget(text) for _, _, text in batch)
            print(
                f"Generating batch {batch_number}/{len(batch_list)} "
                f"(steps {batch[0][0]}–{batch[-1][0]}, {len(batch)} sentence(s), "
                f"max_new_tokens={max_tokens}).",
                flush=True,
            )
            waveforms, sample_rate = model.generate_voice_clone(
                text=[text for _, _, text in batch],
                language=["Spanish"] * len(batch),
                voice_clone_prompt=voice_prompt,
                max_new_tokens=max_tokens,
            )
            if len(waveforms) != len(batch):
                raise RuntimeError(
                    f"Qwen returned {len(waveforms)} audio clips for a batch of {len(batch)} sentences."
                )
            for (step_index, phrase_index, _), waveform in zip(batch, waveforms):
                wav_path = temp / f"step{step_index:02d}_phrase{phrase_index:02d}.wav"
                mp3_path = args.output_dir / f"step{step_index:02d}_phrase{phrase_index:02d}.mp3"
                sf.write(str(wav_path), waveform, sample_rate)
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
                wav_path.unlink(missing_ok=True)
            del waveforms
            print(
                f"Completed batch {batch_number}/{len(batch_list)}; "
                f"saved {min(batch_number * args.batch_size, len(phrases))}/{len(phrases)} clips.",
                flush=True,
            )

    print(f"Generated {len(phrases)} Qwen/DIO sentence clips across {len(steps)} steps in {args.output_dir}.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

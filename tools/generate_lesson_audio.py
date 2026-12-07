#!/usr/bin/env python3
"""Generate DIO-cloned Spanish MP3 clips per complete narration sentence.

Diseñado para GitHub Actions sobre CPU, donde la inferencia es lenta: cada
ejecución puede limitarse a unos pasos concretos (``--steps``), subir cada clip
en el momento (``--upload-base-url``) y saltar los que ya están guardados
(``--skip-existing``). Así una interrupción nunca pierde el trabajo hecho.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

MODEL_ID = "Qwen/Qwen3-TTS-12Hz-0.6B-Base"


def split_sentences(text: str) -> list[str]:
    """Split exactly like the browser, keeping decimal points inside numbers."""
    protected = re.sub(r"(?<=\d)\.(?=\d)", "\0", text)
    return [part.replace("\0", ".").strip()
            for part in re.findall(r"[^.!?]+[.!?]*", protected) if part.strip()]


def batches(items: list[tuple[int, int, str]], size: int):
    """Group short sentences so CPU inference shares model-call overhead."""
    if size < 1:
        raise ValueError("Batch size must be at least one.")
    for start in range(0, len(items), size):
        yield items[start:start + size]


def token_budget(text: str) -> int:
    """Allow roughly 2–3x normal Spanish speech duration, with a hard safety cap."""
    word_count = max(1, len(text.split()))
    return min(512, max(96, word_count * 12))


def parse_steps(spec: str | None) -> list[int] | None:
    """Parse ``"3"``, ``"1-4"``, ``"1,4,7-9"`` into a sorted list of step numbers."""
    if spec is None:
        return None
    spec = spec.strip()
    if not spec or spec.lower() in {"all", "*"}:
        return None
    numbers: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start_text, _, end_text = part.partition("-")
            start, end = int(start_text), int(end_text)
            if start < 1 or end < start:
                raise ValueError(f"Invalid step range: {part}")
            numbers.update(range(start, end + 1))
        else:
            number = int(part)
            if number < 1:
                raise ValueError(f"Invalid step number: {part}")
            numbers.add(number)
    if not numbers:
        raise ValueError(f"Invalid step selection: {spec}")
    return sorted(numbers)


def step_specs(total: int, shards: int) -> list[str]:
    """Split 1..total into contiguous ``"a-b"`` block specs for parallel jobs."""
    if total < 1:
        raise ValueError("A lesson needs at least one step.")
    if shards < 1:
        raise ValueError("Shards must be at least one.")
    size = -(-total // shards)  # ceil
    specs = []
    for start in range(1, total + 1, size):
        end = min(start + size - 1, total)
        specs.append(str(start) if start == end else f"{start}-{end}")
    return specs


def clip_name(step: int, phrase: int) -> str:
    return f"step{step:02d}_phrase{phrase:02d}.mp3"


def _api_request(url: str, token: str, *, data: bytes | None = None,
                 method: str | None = None, timeout: float = 120.0,
                 headers: dict[str, str] | None = None) -> bytes:
    request = urllib.request.Request(url, data=data, method=method)
    request.add_header("Authorization", f"Bearer {token}")
    if data is not None:
        request.add_header("Content-Type", "audio/mpeg")
    for name, value in (headers or {}).items():
        request.add_header(name, value)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"{method or 'GET'} {url} -> HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"{method or 'GET'} {url} -> {exc.reason}") from exc


def fetch_existing_clips(base_url: str, token: str, module: int, lesson: int) -> set[str]:
    raw = _api_request(f"{base_url.rstrip('/')}/internal/audio-pipeline/clips/{module}/{lesson}",
                       token, timeout=60.0)
    payload = json.loads(raw.decode("utf-8"))
    return {str(name) for name in payload.get("clips", [])}


def upload_clip(base_url: str, token: str, module: int, lesson: int,
                step: int, phrase: int, text: str, path: Path) -> None:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    _api_request(f"{base_url.rstrip('/')}/internal/audio-pipeline/audio/{module}/{lesson}/{step}/{phrase}",
                 token, data=path.read_bytes(), method="POST",
                 headers={"X-Audio-Text-SHA256": digest})


def collect_phrases(steps: list, selected: list[int] | None) -> list[tuple[int, int, str]]:
    """Flatten a lesson into (step, phrase, sentence) tuples, validating the shape."""
    if not isinstance(steps, list) or not steps:
        raise ValueError("Lesson must contain at least one step.")
    wanted = set(selected) if selected else None
    phrases: list[tuple[int, int, str]] = []
    for step_index, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            raise ValueError(f"Step {step_index} must be an object.")
        if wanted is not None and step_index not in wanted:
            continue
        sentences = split_sentences(str(step.get("say", "")).strip())
        if not sentences:
            raise ValueError(f"Step {step_index} has no narration sentences.")
        phrases.extend((step_index, phrase_index, sentence)
                       for phrase_index, sentence in enumerate(sentences, start=1))
    if not phrases:
        raise ValueError("No narration sentences matched the requested steps.")
    return phrases


def encode_mp3(waveform, sample_rate: int, wav_path: Path, mp3_path: Path) -> None:
    import soundfile as sf

    sf.write(str(wav_path), waveform, sample_rate)
    try:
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
    finally:
        wav_path.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson-json", required=True, type=Path)
    parser.add_argument("--voice-audio", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--batch-size", type=int, default=2)
    parser.add_argument("--steps", default=None,
                        help='Pasos a generar, p. ej. "3", "1-4" o "1,4,7-9". Por omisión, todos.')
    parser.add_argument("--upload-base-url", default=os.getenv("RENDER_APP_URL", ""),
                        help="URL de la app en Render; si se indica, cada clip se sube al generarse.")
    parser.add_argument("--upload-token", default=os.getenv("AUDIO_PIPELINE_TOKEN", ""),
                        help="Token compartido de la app (por omisión, AUDIO_PIPELINE_TOKEN).")
    parser.add_argument("--skip-existing", action="store_true",
                        help="No regenerar clips que ya existen en el almacenamiento privado.")
    parser.add_argument("--time-budget-seconds", type=int, default=0,
                        help="Detenerse de forma ordenada antes de este tiempo (0 = sin límite).")
    args = parser.parse_args()
    if args.batch_size < 1:
        raise SystemExit("--batch-size must be at least one.")

    if not args.lesson_json.is_file() or not args.voice_audio.is_file():
        raise SystemExit("Lesson JSON or DIO reference file is missing.")
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg is required to compress the generated lesson audio.")

    try:
        lesson = json.loads(args.lesson_json.read_text(encoding="utf-8"))
        selected = parse_steps(args.steps)
        phrases = collect_phrases(lesson["steps"], selected)
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f"Invalid lesson JSON: {exc}") from exc

    module = int(lesson.get("module") or 1)
    lesson_number = int(lesson.get("lesson") or 1)
    base_url = (args.upload_base_url or "").rstrip("/")
    token = args.upload_token or ""
    uploading = bool(base_url)
    if uploading and not token:
        raise SystemExit("Set AUDIO_PIPELINE_TOKEN (o --upload-token) para subir los clips.")
    if uploading and args.skip_existing:
        try:
            existing = fetch_existing_clips(base_url, token, module, lesson_number)
        except RuntimeError as exc:
            raise SystemExit(f"No se pudo leer los clips existentes: {exc}") from exc
        before = len(phrases)
        phrases = [p for p in phrases if clip_name(p[0], p[1]) not in existing]
        print(f"Ya guardados: {before - len(phrases)}/{before} clips; faltan {len(phrases)}.",
              flush=True)
        if not phrases:
            print("Nada que generar: la selección ya está completa.", flush=True)
            return 0

    try:
        import soundfile as sf  # noqa: F401  (valida la dependencia antes de cargar el modelo)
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
    batch_size = args.batch_size
    batch_list = list(batches(phrases, batch_size))
    print(
        f"Loading {MODEL_ID} on CPU with {cpu_threads} thread(s); "
        f"{len(phrases)} sentence clips in {len(batch_list)} batches of up to {batch_size}"
        + (f"; steps {args.steps}." if args.steps else "."),
        flush=True,
    )
    started_at = time.monotonic()
    model = Qwen3TTSModel.from_pretrained(
        MODEL_ID,
        device_map="cpu",
        dtype=torch.float32,
    )
    print(f"Qwen model loaded in {time.monotonic() - started_at:.0f}s; "
          "preparing the DIO voice reference.", flush=True)
    voice_prompt = model.create_voice_clone_prompt(
        ref_audio=str(args.voice_audio),
        x_vector_only_mode=True,
    )

    saved = 0
    out_of_time = False
    with tempfile.TemporaryDirectory(prefix="aula-qwen-tts-") as temp_dir:
        temp = Path(temp_dir)
        for batch_number, batch in enumerate(batch_list, start=1):
            if args.time_budget_seconds and time.monotonic() - started_at > args.time_budget_seconds:
                out_of_time = True
                print(f"Presupuesto de tiempo agotado en el lote {batch_number}/{len(batch_list)}.",
                      flush=True)
                break
            max_tokens = max(token_budget(text) for _, _, text in batch)
            print(
                f"Generating batch {batch_number}/{len(batch_list)} "
                f"(steps {batch[0][0]}–{batch[-1][0]}, {len(batch)} sentence(s), "
                f"max_new_tokens={max_tokens}).",
                flush=True,
            )
            batch_started = time.monotonic()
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
            for (step_index, phrase_index, phrase_text), waveform in zip(batch, waveforms):
                name = clip_name(step_index, phrase_index)
                mp3_path = args.output_dir / name
                encode_mp3(waveform, sample_rate, temp / name.replace(".mp3", ".wav"), mp3_path)
                if uploading:
                    upload_clip(base_url, token, module, lesson_number, step_index, phrase_index, phrase_text, mp3_path)
                saved += 1
            del waveforms
            elapsed = time.monotonic() - started_at
            per_clip = elapsed / saved if saved else 0
            remaining = len(phrases) - saved
            eta = f"; ETA {remaining * per_clip / 60:.0f} min" if per_clip and remaining else ""
            print(
                f"Completed batch {batch_number}/{len(batch_list)} in "
                f"{time.monotonic() - batch_started:.0f}s; "
                f"saved {saved}/{len(phrases)} clips{eta}.",
                flush=True,
            )

    if out_of_time:
        print(f"PARCIAL: {saved}/{len(phrases)} clips guardados. "
              "Vuelve a ejecutar el workflow: los clips existentes se omiten.", flush=True)
        return 3
    print(f"Generated {saved} Qwen/DIO sentence clips in {args.output_dir}.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

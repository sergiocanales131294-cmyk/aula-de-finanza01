#!/usr/bin/env python3
"""Aplica el modelo editorial adjunto a M1–M5 y crea puentes de continuidad.

No elimina contenido ni audio. Conserva los conceptos de cada clase; el JSON
adjunto se usa literalmente como modelo de M1L1. Las marcas data-at vinculan
fórmulas y elementos de pizarra con la frase que los explica.
"""
from __future__ import annotations
import html
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "app" / "content"
REFERENCE = ROOT / "capitulo_1_revision_estructura_visual.json"
COURSE = json.loads((CONTENT / "curso.json").read_text(encoding="utf-8"))["modules"]


def spoken_parts(text: str) -> list[str]:
    protected = re.sub(r"(?<=\d)\.(?=\d)", "\x00", text or "")
    return [part.replace("\x00", ".").strip()
            for part in re.findall(r"[^.!?]+[.!?]*", protected) if part.strip()]


def words(text: str) -> list[str]:
    text = html.unescape(re.sub(r"<[^>]*>", " ", text)).lower()
    text = "".join(ch for ch in unicodedata.normalize("NFD", text)
                   if unicodedata.category(ch) != "Mn")
    return re.findall(r"[a-z0-9]+", text)


def cue_for(label: str, parts: list[str]) -> int:
    stop = {"para", "como", "desde", "sobre", "entre", "tus", "sus", "todo", "cada",
            "porque", "cuando", "donde", "tambien", "hacia", "antes", "despues", "que",
            "con", "por", "del", "las", "los", "una", "uno", "unos", "unas", "al",
            "se", "de", "en", "y", "o", "a", "el"}
    tokens = [token for token in words(label) if len(token) > 3 and token not in stop]
    if not tokens:
        return max(0, len(parts) - 1)
    scores = []
    for idx, part in enumerate(parts):
        sentence = words(part)
        scores.append(sum(token in sentence for token in tokens) / len(tokens))
    peak = max(scores, default=0)
    if peak < .15:
        return max(0, len(parts) - 1)
    # Ties resolve to the last matching sentence, avoiding a premature formula.
    return max(idx for idx, score in enumerate(scores) if score == peak)


def set_cue(board: str, tag: str, cue: int, *, class_name: str = "", contains: str = "") -> str:
    pattern = re.compile(rf"<{tag}([^>]*)>(.*?)</{tag}>", re.I | re.S)
    changed = False
    def replace(match: re.Match[str]) -> str:
        nonlocal changed
        if changed:
            return match.group(0)
        attrs, body = match.group(1), match.group(2)
        cm = re.search(r"class=['\"]([^'\"]+)['\"]", attrs, re.I)
        classes = cm.group(1).split() if cm else []
        if class_name and class_name not in classes:
            return match.group(0)
        if contains and contains.lower() not in body.lower():
            return match.group(0)
        attrs = re.sub(r"\s+data-at=['\"]\d+['\"]", "", attrs, flags=re.I)
        changed = True
        return f"<{tag}{attrs} data-at='{cue}'>{body}</{tag}>"
    return pattern.sub(replace, board)


def sync_board(board: str, say: str) -> str:
    parts = spoken_parts(say)
    if not parts:
        return board
    for tag in ("div", "span"):
        pattern = re.compile(rf"<{tag}([^>]*)>(.*?)</{tag}>", re.I | re.S)
        def mark(match: re.Match[str]) -> str:
            attrs, body = match.group(1), match.group(2)
            if re.search(r"\bdata-at\s*=", attrs, re.I):
                return match.group(0)
            cm = re.search(r"class=['\"]([^'\"]+)['\"]", attrs, re.I)
            classes = cm.group(1).split() if cm else []
            if tag == "div" and not set(classes).intersection({"big", "formula", "insight", "case-value", "case-rule"}):
                return match.group(0)
            if tag == "span" and not classes:
                cue = cue_for(body, parts)
            else:
                cue = 0 if "big" in classes else cue_for(body, parts)
            return f"<{tag}{attrs} data-at='{cue}'>{body}</{tag}>"
        board = pattern.sub(mark, board)
    return board


def main() -> None:
    reference = json.loads(REFERENCE.read_text(encoding="utf-8"))
    if reference.get("title") != COURSE[0]["lessons"][0]:
        raise SystemExit("El JSON modelo debe conservar el título oficial de M1L1.")

    # El JSON adjunto es la clase modelo literal; se precisan sus cues visuales.
    b2 = reference["steps"][1]["board"]
    for token, cue in (("ENTRADA", 4), ("SALIDA", 2), ("RESULTADO", 6)):
        b2 = set_cue(b2, "span", cue, contains=token)
    b2 = set_cue(b2, "div", 5, class_name="insight", contains="Ejemplo:")
    reference["steps"][1]["board"] = b2
    b11 = reference["steps"][10]["board"]
    b11 = set_cue(b11, "div", 3, class_name="formula")
    for token in ("$150", "$100", "$50"):
        b11 = set_cue(b11, "span", 6, contains=token)
    b11 = set_cue(b11, "div", 7, class_name="insight")
    reference["steps"][10]["board"] = b11
    (CONTENT / "m01" / "l01.json").write_text(
        json.dumps(reference, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    previous = ""
    transitions_added = 0
    for module in range(1, 6):
        lessons = COURSE[module - 1]["lessons"]
        for lesson in range(1, 11):
            path = CONTENT / f"m{module:02d}" / f"l{lesson:02d}.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            data["title"] = lessons[lesson - 1]
            data.setdefault("objective", "Comprender el tema, aplicarlo a las finanzas personales y decidir con prudencia.")
            data.setdefault("video_url", "")
            for step in data.get("steps", []):
                step["board"] = sync_board(step.get("board", ""), step.get("say", ""))

            if (module, lesson) != (1, 1) and data.get("steps"):
                opening = data["steps"][0]["say"].strip()
                previous_spoken = re.sub(r"\s*\(integrador\)\s*$", "", previous, flags=re.I)
                if previous_spoken and previous_spoken.lower() not in opening.lower():
                    welcome_ends = list(re.finditer(r"(?<=[.!?])\s+", opening))
                    insert_at = welcome_ends[1].end() if len(welcome_ends) > 1 else (welcome_ends[0].end() if welcome_ends else 0)
                    bridge = (f"Esta clase continúa lo que trabajamos en «{previous_spoken}». "
                              "Usaremos esa base para dar el siguiente paso, con ejemplos que puedas adaptar a tu sueldo y tus decisiones.")
                    data["steps"][0]["say"] = opening[:insert_at] + " " + bridge + opening[insert_at:]
                    data["steps"][0]["board"] = sync_board(data["steps"][0]["board"], data["steps"][0]["say"])
                    transitions_added += 1

            next_module, next_lesson = (module, lesson + 1) if lesson < 10 else (module + 1, 1)
            if next_module <= 5:
                next_title = COURSE[next_module - 1]["lessons"][next_lesson - 1]
            elif module == 5:
                next_title = COURSE[5]["lessons"][0]
            else:
                next_title = ""
            if next_title and data.get("steps"):
                last = data["steps"][-1]
                if "siguiente" not in last["say"].lower() and next_title.lower() not in last["say"].lower():
                    last["say"] = last["say"].rstrip() + (
                        f" En la siguiente clase conectaremos esta base con «{next_title}». "
                        "Así podrás avanzar paso a paso, sin perder de vista cómo afecta cada decisión a tus finanzas personales."
                    )
                    transitions_added += 1
                board = last.get("board", "")
                if "Siguiente:" not in html.unescape(board):
                    cue = max(0, len(spoken_parts(last["say"])) - 1)
                    board += f"<div class='insight' data-at='{cue}'>Siguiente: {html.escape(next_title)}</div>"
                last["board"] = board
            for step in data.get("steps", []):
                step["say"] = re.sub(r"\s*\(integrador\)", "", step.get("say", ""), flags=re.I)
            if (module, lesson) == (1, 1):
                data["steps"][2]["board"] = data["steps"][2]["board"].replace(
                    "Distingue el origen del ingreso y considera también los costos, la estabilidad y el esfuerzo que requiere.",
                    "Distingue origen, costos y estabilidad del ingreso.")
                data["steps"][11]["board"] = data["steps"][11]["board"].replace(
                    "La evaluación de plataforma viene después de este cierre. El siguiente capítulo continuará construyendo sobre lo aprendido.",
                    "La evaluación viene después; el siguiente capítulo continúa este recorrido.")
            path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            previous = lessons[lesson - 1]
    print("M1L1 reemplazada por el modelo adjunto; puentes y marcas visuales aplicados a M1–M5.")
    print(f"Puentes de continuidad añadidos: {transitions_added}.")

if __name__ == "__main__":
    main()

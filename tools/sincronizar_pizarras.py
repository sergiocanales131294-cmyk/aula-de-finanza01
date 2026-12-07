#!/usr/bin/env python3
"""Regenera las tarjetas de pizarra con frases y ejemplos sincronizados.

Cada tarjeta lleva data-at, el índice de la oración exacta de la narración que
la activa en el reproductor. Las expresiones del tipo «50 por ciento son 600»
se convierten además en tarjetas numéricas breves (50% → 600).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "app" / "content"

NUMBER_WORDS = {
    "cero": 0, "un": 1, "uno": 1, "una": 1, "unos": 1, "unas": 1,
    "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6,
    "siete": 7, "ocho": 8, "nueve": 9, "diez": 10, "once": 11,
    "doce": 12, "trece": 13, "catorce": 14, "quince": 15,
    "dieciseis": 16, "diecisiete": 17, "dieciocho": 18, "diecinueve": 19,
    "veinte": 20, "veintiuno": 21, "veintiun": 21, "veintiuna": 21,
    "veintidos": 22, "veintitres": 23, "veinticuatro": 24,
    "veinticinco": 25, "veintiseis": 26, "veintisiete": 27,
    "veintiocho": 28, "veintinueve": 29, "treinta": 30, "cuarenta": 40,
    "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80,
    "noventa": 90, "cien": 100, "ciento": 100, "doscientos": 200,
    "trescientos": 300, "cuatrocientos": 400, "quinientos": 500,
    "seiscientos": 600, "setecientos": 700, "ochocientos": 800,
    "novecientos": 900, "mil": 1000, "millon": 1_000_000,
    "millones": 1_000_000,
}
EXAMPLE_MARKERS = (
    "por ejemplo", "ejemplo con", "en el ejemplo", "imagina", "supón",
    "supongamos", "considera", "resolvamos", "caso práctico", "caso de",
)
FINANCE_TERMS = (
    "dólar", "ingreso", "gasto", "saldo", "tasa", "pago", "aporte",
    "por ciento", "precio", "deuda", "meta", "costo", "coste", "fondo",
    "tarjeta", "renta", "alquiler", "presupuesto", "ahorra", "recibe",
    "ganas", "cuota", "prima", "deducible", "margen", "flujo",
)


def normalize(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text.lower())
                   if unicodedata.category(c) != "Mn")


def sentences(text: str) -> list[str]:
    # A decimal point is not a sentence boundary (for example, 0.20%).
    protected = re.sub(r"(?<=\d)\.(?=\d)", "\x00", text)
    return [part.replace("\x00", ".").strip() for part in re.findall(r"[^.!?]+[.!?]*", protected) if part.strip()]


def number_value(words: list[str]) -> int | None:
    total = group = 0
    saw_number = False
    for word in words:
        if word == "y":
            continue
        if word.isdigit():
            group += int(word)
            saw_number = True
            continue
        value = NUMBER_WORDS.get(word)
        if value is None:
            return None
        saw_number = True
        if value in (1000, 1_000_000):
            total += max(group, 1) * value
            group = 0
        else:
            group += value
    return total + group if saw_number else None


def is_number_token(token: str) -> bool:
    return token in NUMBER_WORDS or token.isdigit()


def percent_equations(text: str, dollars: bool) -> list[str]:
    """Extract explicit Spanish percentage equations from a spoken sentence."""
    tokens = re.findall(r"\d+|[a-záéíóúüñ]+|[,;:.!?]", text.lower())
    tokens = [normalize(token) if token[0].isalpha() else token for token in tokens]
    equations = []
    for idx in range(len(tokens) - 1):
        if tokens[idx:idx + 2] != ["por", "ciento"]:
            continue
        # Read the percentage value immediately before «por ciento».
        left, j = [], idx - 1
        while j >= 0:
            if is_number_token(tokens[j]):
                left.append(tokens[j]); j -= 1
            elif (tokens[j] == "y" and j > 0 and is_number_token(tokens[j - 1])
                  and left and NUMBER_WORDS.get(left[-1], 10) <= 9):
                left.append(tokens[j]); j -= 1
            else:
                break
        left.reverse()
        pct = number_value(left)
        if pct is None:
            continue
        # Find the relation word directly after the percentage phrase.
        rel = next((k for k in range(idx + 2, min(idx + 7, len(tokens)))
                    if tokens[k] in {"son", "equivale", "equivalen", "representa", "representan"}), None)
        if rel is None:
            continue
        right, k = [], rel + 1
        if tokens[rel] == "equivale" and k < len(tokens) and tokens[k] == "a":
            k += 1
        while k < len(tokens):
            token = tokens[k]
            if token in {",", ";", ":", ".", "!", "?"}:
                break
            if token == "y" and k + 1 < len(tokens) and is_number_token(tokens[k + 1]):
                # In «360 y 20 por ciento», the conjunction begins the next equation.
                end = k + 2
                while end < len(tokens) and is_number_token(tokens[end]):
                    end += 1
                if tokens[end:end + 2] == ["por", "ciento"]:
                    break
            if not is_number_token(token) and token != "y":
                break
            right.append(token); k += 1
        amount = number_value(right)
        if amount is None:
            continue
        symbol = "$" if dollars else ""
        label = f"{pct}% → {symbol}{amount:,}".replace(",", " ")
        if label not in equations:
            equations.append(label)
    return equations


def is_numeric_example(text: str) -> bool:
    clean = normalize(text)
    words = re.findall(r"[a-z]+", clean)
    has_number = bool(re.search(r"\d", clean)) or any(NUMBER_WORDS.get(word, 0) >= 2 for word in words)
    has_currency = bool(re.search(r"(?:\$|\b(?:dolares?|usd)\b)", clean))
    money_context = has_currency or any(term in clean for term in (
        "ingreso", "sueldo", "salario", "gasto", "deuda", "ahorro", "saldo",
        "presupuesto", "cuota", "interes", "pago", "costo", "precio", "renta"))
    explicit = any(normalize(marker) in clean for marker in EXAMPLE_MARKERS)
    action = bool(re.search(r"\b(?:gana\w*|ganaste|recibe\w*|recibi\w*|llega\w*|paga\w*|pagaste|gasta\w*|gastaste|cuesta|costaba|ahorra\w*|reserva\w*|aparta\w*|son|quedan|queda|suma|asciende\w*|equivale\w*)\b", clean))
    return has_number and money_context and (explicit or action)


def short_excerpt(sentence: str, words: int = 24) -> str:
    clean = sentence.strip()
    normalized = normalize(clean)
    # Put the worked example itself on the board, not its verbal introduction.
    for marker in ("por ejemplo,", "por ejemplo:", "en el ejemplo,", "en el ejemplo:",
                   "imagina que ", "supón que ", "supongamos que "):
        position = normalized.find(normalize(marker))
        if position >= 0:
            clean = clean[position + len(marker):].lstrip(" ,:;")
            break
    parts = clean.split()
    label = " ".join(parts[:words])
    if len(parts) > words:
        label = label.rstrip(" ,:;—–-") + "…"
    return label


def select_cards(parts: list[str], step_text: str, include_fallback: bool = True) -> list[tuple[int, str]]:
    dollars = "dólar" in normalize(step_text) or "usd" in normalize(step_text)
    cards: list[tuple[int, str]] = []
    for phrase_index, phrase in enumerate(parts):
        for equation in percent_equations(phrase, dollars):
            cards.append((phrase_index, equation))
    if len(cards) >= 3:
        return cards[:4]

    used = {idx for idx, _ in cards}
    examples = [(idx, phrase) for idx, phrase in enumerate(parts)
                if idx not in used and is_numeric_example(phrase)]
    # Prioritize explicit worked examples, then show them in speaking order.
    examples.sort(key=lambda pair: (
        -sum(normalize(marker) in normalize(pair[1]) for marker in EXAMPLE_MARKERS),
        -sum(char.isdigit() for char in pair[1]), pair[0]))
    for idx, phrase in examples:
        cards.append((idx, short_excerpt(phrase)))
        used.add(idx)
        if len(cards) >= 4:
            return sorted(cards, key=lambda pair: pair[0])

    if not cards and include_fallback:
        # No numeric case in this passage: surface three actual instructional phrases.
        targets = [max(0, round((len(parts) - 1) * ratio)) for ratio in (.18, .5, .82)]
        for idx in targets:
            if idx not in used:
                cards.append((idx, short_excerpt(parts[idx], 8)))
                used.add(idx)
            if len(cards) >= 3:
                break
    return sorted(cards, key=lambda pair: pair[0])


def board_html(title: str, parts: list[str], step_text: str) -> str:
    cards = select_cards(parts, step_text)
    title_html = html.escape(title)
    spans = "".join(f"<span data-at='{idx}'>{html.escape(label)}</span>" for idx, label in cards)
    return f"<div class='big' data-at='0'>{title_html}</div><div class='coins'>{spans}</div>"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modulo", type=int, help="Solo regenerar este módulo.")
    parser.add_argument("--dry-run", action="store_true", help="Mostrar cambios sin guardar JSON.")
    parser.add_argument("--solo-ejemplos", action="store_true", help="Actualizar solo pizarras de M1 con ejemplos numéricos explícitos.")
    args = parser.parse_args()
    modules = json.loads((ROOT / "curso.json").read_text(encoding="utf-8"))["modules"]
    changed = 0
    for module in modules:
        if args.modulo and module["n"] != args.modulo:
            continue
        for lesson_number in range(1, 11):
            path = ROOT / f"m{module['n']:02d}" / f"l{lesson_number:02d}.json"
            if not path.exists():
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            for step_index, step in enumerate(data.get("steps", []), 1):
                # La clase 1 ya tiene ecuaciones y ejemplos diseñados a mano.
                if module["n"] == 1 and lesson_number == 1:
                    continue
                parts = sentences(str(step.get("say", "")))
                if not parts:
                    continue
                if args.solo_ejemplos:
                    if module["n"] != 1 or not select_cards(parts, str(step.get("say", "")), False):
                        continue
                step["board"] = board_html(str(step.get("title", f"Paso {step_index}")),
                                            parts, str(step.get("say", "")))
                changed += 1
            if not args.dry_run:
                path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Pizarras sincronizadas: {changed}" + (" (simulación)" if args.dry_run else ""))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

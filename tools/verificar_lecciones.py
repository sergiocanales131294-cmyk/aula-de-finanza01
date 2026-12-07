#!/usr/bin/env python3
"""Valida estructura, quizzes y sincronía entre frases y pizarras de M1 a M10."""
from __future__ import annotations
import html, json, re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent/"app"/"content"
errors=[]
checked=0
lesson_fingerprints={module:set() for module in range(1,11)}
quiz_fingerprints={module:set() for module in range(1,11)}
opening_fingerprints=set()
for module in range(1,11):
    for lesson_no in range(1,11):
        path=ROOT/f"m{module:02d}"/f"l{lesson_no:02d}.json"
        if not path.exists():
            errors.append(f"Falta {path.relative_to(ROOT)}")
            continue
        try:
            data=json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"JSON inválido {path.name}: {exc}")
            continue
        checked+=1
        if len(data.get("steps",[])) != 12:
            errors.append(f"{path.name}: se esperaban 12 pasos")
        if len(data.get("questions",[])) != 14:
            errors.append(f"{path.name}: se esperaban 14 preguntas")
        words=sum(len(step.get("say","").split()) for step in data.get("steps",[]))
        if words < 600:
            errors.append(f"{path.name}: contenido insuficiente ({words} palabras)")
        if any(len(step.get("say","").split()) < 20 for step in data.get("steps",[])):
            errors.append(f"{path.name}: un paso necesita más desarrollo oral")
        if data.get("steps"):
            first=data["steps"][0]
            opening=first.get("say","")
            opening_protected=re.sub(r"(?<=\d)\.(?=\d)","\x00",opening)
            opening_parts=[p.replace("\x00",".").strip() for p in re.findall(r"[^.!?]+[.!?]*",opening_protected) if p.strip()]
            if not re.match(r"(?i)^(?:hola|¡qué|te doy|me alegra|qué gusto|gracias)\b",opening):
                errors.append(f"{path.name}: la apertura debe saludar de forma amable")
            opening_topic=data["title"]
            if opening_topic.lower() not in " ".join(opening_parts[:4]).lower():
                errors.append(f"{path.name}: la apertura no presenta claramente el tema")
            opening_fingerprint=" ".join(opening_parts[:4])
            if opening_fingerprint in opening_fingerprints:
                errors.append(f"{path.name}: la apertura repite literalmente otra clase")
            opening_fingerprints.add(opening_fingerprint)
        fingerprint=" ".join(step.get("say","") for step in data.get("steps",[]))
        if fingerprint in lesson_fingerprints[module]:
            errors.append(f"{path.name}: narración duplicada dentro del módulo")
        lesson_fingerprints[module].add(fingerprint)
        quiz_fingerprint=" ".join(q.get("q","")+" "+q.get("answer","") for q in data.get("questions",[]))
        if module >= 5 and quiz_fingerprint in quiz_fingerprints[module]:
            errors.append(f"{path.name}: examen duplicado dentro del módulo")
        quiz_fingerprints[module].add(quiz_fingerprint)
        ids=set()
        for q in data.get("questions",[]):
            if q.get("id") in ids:
                errors.append(f"{path.name}: id de pregunta repetido {q.get('id')}")
            ids.add(q.get("id"))
            options=q.get("options",[])
            if len(options)<3 or q.get("answer") not in options:
                errors.append(f"{path.name}: respuesta/opciones inválidas en {q.get('id')}")
            if len(set(options)) != len(options):
                errors.append(f"{path.name}: opciones duplicadas en {q.get('id')}")
            if not q.get("explanation"):
                errors.append(f"{path.name}: falta explicación en pregunta {q.get('id')}")
        for step in data.get("steps",[]):
            say=step.get("say","")
            protected=re.sub(r"(?<=\d)\.(?=\d)","\x00",say)
            parts=[p.replace("\x00",".").strip() for p in re.findall(r"[^.!?]+[.!?]*",protected) if p.strip()]
            board=step.get("board","")
            cues=[int(cue) for cue in re.findall(r"data-at=['\"](\d+)['\"]",board)]
            for cue in cues:
                if cue>=len(parts):
                    errors.append(f"{path.name}/{step.get('title')}: data-at={cue} excede {len(parts)} frases")
            if cues != sorted(cues):
                errors.append(f"{path.name}/{step.get('title')}: elementos de pizarra fuera del orden de narración")
            if not board.strip() or "<div" not in board:
                errors.append(f"{path.name}/{step.get('title')}: pizarra vacía")
            for match in re.finditer(r"<(?P<tag>div|span)\b[^>]*data-at=['\"](?P<cue>\d+)['\"][^>]*>(?P<label>.*?)</(?P=tag)>",board,re.I|re.S):
                cue=int(match.group("cue"))
                label=html.unescape(re.sub(r"<[^>]+>","",match.group("label"))).strip().lower()
                spoken=html.unescape(parts[cue]).lower() if cue<len(parts) else ""
                if not label or label not in spoken:
                    errors.append(f"{path.name}/{step.get('title')}: pizarra no coincide con frase {cue}: {label!r}")
                if len(label)>100:
                    errors.append(f"{path.name}/{step.get('title')}: nota de pizarra demasiado extensa")
            if "…" in board or "..." in board:
                errors.append(f"{path.name}/{step.get('title')}: la pizarra contiene un fragmento truncado")

print(f"Lecciones revisadas: {checked}/100")
if errors:
    print("Errores:")
    for error in errors: print(f"- {error}")
    sys.exit(1)
print("Estructura, duración, evaluaciones y marcas de sincronía: correctas.")

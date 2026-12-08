#!/usr/bin/env python3
"""Valida estructura, quizzes y sincronía entre frases y pizarras de M1 a M10."""
from __future__ import annotations
import html, json, re, sys, unicodedata
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent/"app"/"content"
COURSE=json.loads((ROOT/"curso.json").read_text(encoding="utf-8"))["modules"]
errors=[]
checked=0
lesson_fingerprints={module:set() for module in range(1,11)}
quiz_fingerprints={module:set() for module in range(1,11)}
opening_fingerprints=set()
BOARD_STOPWORDS={"para","como","desde","sobre","entre","tus","sus","todo","cada","porque","cuando","donde","tambien","hacia","antes","despues","que","con","por","del","las","los","una","uno","unos","unas","al","se","de","en","y","o","a","el","la"}
def board_tokens(value: str) -> set[str]:
    normalized=html.unescape(value).lower()
    normalized="".join(ch for ch in unicodedata.normalize("NFD",normalized) if unicodedata.category(ch)!="Mn")
    tokens=re.findall(r"[a-z0-9]+",normalized)
    result=set()
    for token in tokens:
        if token in BOARD_STOPWORDS: continue
        if len(token)>5 and token.endswith("es"): token=token[:-2]
        elif len(token)>4 and token.endswith("s"): token=token[:-1]
        result.add(token)
    return result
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
        if words < 450:
            errors.append(f"{path.name}: contenido insuficiente ({words} palabras; mínimo 450)")
        if any(len(step.get("say","").split()) < 15 for step in data.get("steps",[])):
            errors.append(f"{path.name}: un paso necesita más desarrollo oral")
        official_title=COURSE[module-1]["lessons"][lesson_no-1]
        if data.get("title")!=official_title:
            errors.append(f"{path.name}: el título debe coincidir con el título oficial de curso.json")
        if data.get("steps"):
            first=data["steps"][0]
            opening=first.get("say","")
            opening_protected=re.sub(r"(?<=\d)\.(?=\d)","\x00",opening)
            opening_parts=[p.replace("\x00",".").strip() for p in re.findall(r"[^.!?]+[.!?]*",opening_protected) if p.strip()]
            opening_topic=re.sub(r"\s*\(integrador\)\s*$","",official_title,flags=re.I)
            expected_welcome=f"¡Bienvenido a la clase {lesson_no} del módulo {module}! Hoy veremos «{opening_topic}»."
            if module <= 5:
                if not opening.lower().startswith(expected_welcome.lower()):
                    errors.append(f"{path.name}: debe dar la bienvenida con número de clase, módulo y tema")
                if opening_topic.lower() not in " ".join(opening_parts[:2]).lower():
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
        for step_index,step in enumerate(data.get("steps",[])):
            say=step.get("say","")
            if module <= 5 and "(integrador)" in say.lower():
                errors.append(f"{path.name}/{step.get('title')}: la voz no debe leer la etiqueta integrador")
            protected=re.sub(r"(?<=\d)\.(?=\d)","\x00",say)
            parts=[p.replace("\x00",".").strip() for p in re.findall(r"[^.!?]+[.!?]*",protected) if p.strip()]
            board=step.get("board","")
            case_step = 9 if module == 2 and lesson_no == 7 else 10
            if module <= 5 and step_index == case_step:
                if not any(word in parts[0].lower() for word in ("sueldo", "salario", "córdobas")):
                    errors.append(f"{path.name}/{step.get('title')}: el caso debe partir del ingreso del estudiante")
            if step_index==0:
                heading=re.search(r"<div\b[^>]*class=['\"]big['\"][^>]*>(.*?)</div>",board,re.I|re.S)
                board_title=html.unescape(re.sub(r"<[^>]+>","",heading.group(1))).strip() if heading else ""
                if board_title!=official_title:
                    errors.append(f"{path.name}: la primera pizarra debe mostrar el título oficial de la clase")
            cues=[int(cue) for cue in re.findall(r"data-at=['\"](\d+)['\"]",board)]
            if module <= 5 and step_index == case_step and not {0, 1, 2, 3}.issubset(set(cues)):
                errors.append(f"{path.name}/{step.get('title')}: el caso no sincroniza sus cuatro momentos visuales")
            for cue in cues:
                if cue>=len(parts):
                    errors.append(f"{path.name}/{step.get('title')}: data-at={cue} excede {len(parts)} frases")
            if not board.strip() or "<div" not in board:
                errors.append(f"{path.name}/{step.get('title')}: pizarra vacía")
            for match in re.finditer(r"<(?P<tag>div|span)\b[^>]*data-at=['\"](?P<cue>\d+)['\"][^>]*>(?P<label>.*?)</(?P=tag)>",board,re.I|re.S):
                cue=int(match.group("cue"))
                label=html.unescape(re.sub(r"<[^>]+>","",match.group("label"))).strip()
                if not label:
                    errors.append(f"{path.name}/{step.get('title')}: nota de pizarra vacía en frase {cue}")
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

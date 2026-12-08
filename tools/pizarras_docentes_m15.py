#!/usr/bin/env python3
"""Construye pizarras docentes claras para M1–M5: esquemas, casos y fórmulas.

Las pizarras no vuelven a copiar la narración. Usan títulos, relaciones visuales,
frases clave completas y los datos de los casos como nodos o cálculos.
"""
from __future__ import annotations
import html, importlib.util, json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "app" / "content"
TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from redisenar_modulos35 import M5_STAGES, sentences

COURSE = json.loads((ROOT / "curso.json").read_text(encoding="utf-8"))["modules"]

def load_specs(file, name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / file)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod

C34 = load_specs("crear_modulos34.py", "visual_specs_34")
STOP = set("el la los las un una unos unas de del al a en y o por para con que se su sus tu tus es son como si no antes despues cuando cada puede pueden debe deben primero luego tambien según segun sobre entre hacia esta este estos estas una todo toda con sin desde hasta donde quien quienes muy mas menos pero porque entonces durante otro otra otros otras frase caso ejemplo además ademas relacion relaciona relacionar guia practica resumen paso siguiente comun comunes completo completa frecuentes error errores numero final trabajo hoy mañana".split())
VERBS = set("separan separa separando prioriza priorizar priorizan permite permiten busca buscan buscar registra registran revisar revisa calcula calcular compara comparar muestran muestra explica explican define definir elegir elige usar usa usan utilizar utiliza protege proteger incluye incluir cambia cambiar depende dependen genera generar ocurre ocurren hacer toma tomar recibe recibir produce producir pagar paga gastan entrar entra sale salen guardar guarda mantener convierte convertir anota demuestra ayuda reducen reducir aumentar aumenta mejorar evita puedes puede deben debe propone describe dividir identifica conocer entiende considera consulta confirma prueba medir ofrece colocar necesitar necesitas necesita significa significan representan representa implica implican cuesta costar podria podrian parece parecen estima estimacion compra vender vende garantiza garantizado prometen promete prometer invertir invierte invierten adquirir adquiere ahorrar ahorra ahorran cuenta cuentan llamar vendria venir ser estar tener resulta resultan quedar formar dar hacen trabajar funciona aplicar avanzar causa causas habitual afirmar afirma separar parte partes variar variable varia calcular calculo calculando reducirse diferencia distinto distinta requiere requerir necesitan mostrar mostraría asigna asignar explicar explicado explica puede puede presentar presentan aceptar aceptar aceptar obtener obtiene implica aprovechar determinan determina conecta relaciona convertir produce convertirse añadir anade genera ganar gana entregar entrega describe describir usa utilizar incluye interesar comprueba comprueban ofrece funciona funciona apuntar anotar aplicar investiga investigar comprobar proteger invertir pagar financiar propone elegir registra vincula compara pesa debe deben considera considerar aumentar disminuir riesgo decir preguntarte seguir seguirse".split())

def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")

def cue_for(text: str, say: str) -> int:
    parts = sentences(say)
    target = set(re.findall(r"[a-z0-9]+", norm(text))) - STOP
    if not parts:
        return 0
    scored = []
    for i, part in enumerate(parts):
        words = set(re.findall(r"[a-z0-9]+", norm(part))) - STOP
        score = len(target & words) / max(1, len(target))
        scored.append((score, i))
    # Si una nota toca varias frases, elige la de mayor coincidencia; los empates
    # van a la última para no adelantar una fórmula que se explica después.
    score, index = max(scored)
    return index if score >= 0.35 else len(parts) - 1

def tags(text: str, max_items=4):
    text = re.sub(r"\([^)]*\)", " ", text)
    words = re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9$%]+(?:[.,][0-9]+)?", text)
    result = []
    for word in words:
        n = norm(word).strip(".,")
        if n in STOP or n in VERBS or n.endswith(("ando", "iendo", "aron", "ieron", "aba", "aban", "amos", "imos", "arán", "eria")) or len(n) < 3 or n in {"dolar", "dolares", "usd"}:
            continue
        value = word.strip(".,")
        if value.lower() not in [x.lower() for x in result]:
            result.append(value)
        if len(result) >= max_items:
            break
    return result

def esc(s):
    return html.escape(str(s), quote=False)

def resolved_cue(label, cue):
    if isinstance(cue, int):
        return cue
    if isinstance(cue, str) and cue.strip():
        return cue_for(label, cue)
    return None

def node(label, cue, kind=""):
    # Every diagram element is pinned to the phrase that explains it.
    cls = f" class='{kind}'" if kind else ""
    at = resolved_cue(label, cue)
    mark = f" data-at='{at}'" if at is not None else ""
    return f"<span{cls}{mark}>{esc(label)}</span>"

def ordered_labels(labels, cue):
    clean = [x.strip() for x in labels if x and x.strip()]
    if not isinstance(cue, str) or not cue.strip():
        return clean
    return [x for _, x in sorted(enumerate(clean), key=lambda row: (resolved_cue(row[1], cue), row[0]))]

def flow(labels, cue):
    labels = ordered_labels(labels, cue)
    return "<div class='flow'>" + "".join(node(x, cue) for x in labels) + "</div>" if labels else ""

def cards(labels, cue):
    labels = ordered_labels(labels, cue)
    return "<div class='concepts'>" + "".join(node(x, cue) for x in labels) + "</div>" if labels else ""

def formula(value, cue):
    if cue is None:
        return f"<div class='formula'>{esc(value)}</div>"
    if isinstance(cue, str):
        cue = cue_for(value, cue)
    return f"<div class='formula' data-at='{cue}'>{esc(value)}</div>"

def case_visual(title, action, say, cue):
    """Show a concrete example as a flow, branch, comparison, or calculation."""
    text = action.strip().rstrip(".")
    cue_value = cue_for(text or title, say) if isinstance(cue, str) else cue
    # Explicit case shorthand: amount: option A, option B or option C + criterion.
    m = re.match(r"^([^:]{1,35}):\s*(.+)$", text)
    if m:
        lead, rest = m.group(1).strip(), m.group(2).strip()
        criterion = ""
        crit = re.search(r"\bseg[uú]n\s+(.+)$", rest, re.I)
        if crit:
            criterion = crit.group(1).strip()
            rest = rest[:crit.start()].strip(" ,")
        options = [x.strip() for x in re.split(r",|\s+o\s+|\s+vs\.?\s+|\s+frente a\s+", rest, flags=re.I) if x.strip()]
        if len(options) >= 2:
            cells = "<div class='case-branches'>" + "".join(node(x, cue) for x in options[:4]) + "</div>"
            foot = f"<div class='case-rule' >{esc(criterion)}</div>" if criterion else ""
            return f"<div class='case-value' >{esc(lead)}</div>{cells}{foot}"
    # A calculation or equation is written as a complete mathematical relation.
    if re.search(r"(?:=|\b\d+\s*[+−×÷/]\s*\d+|\d+\s*%|→)", text):
        if "→" in text:
            return flow([part.strip() for part in text.split("→")], cue)
        return formula(text, cue)
    # Parse a case narrative into the observed quantities and the decision chain.
    amounts = re.findall(r"(?:\$\s?\d[\d,.]*|\d[\d,.]*\s?(?:USD|d[oó]lares?|por ciento|%))", say, re.I)
    if amounts:
        amount_nodes = []
        for amount in amounts[:3]:
            amount_nodes.append(amount.strip())
        # Use explicit case-title nouns for the branches; never shorten a sentence.
        title_terms = tags(title, 4)
        if len(title_terms) >= 2:
            return f"<div class='case-value' >{esc(' · '.join(amount_nodes))}</div>" + cards(title_terms, say)
        return f"<div class='case-value' >{esc(' · '.join(amount_nodes))}</div>" + flow(["dato", "cálculo", "decisión"], say)
    # Cases without amounts are still drawn as a sequence of evidence and choice.
    terms = tags(text, 4)
    if len(terms) >= 3:
        return flow(terms, cue)
    return cards(terms or tags(title), cue)

M35_KEY_MAP = {
    (2, 1, 0): ("flow", ["Capital inicial", "Rendimiento reinvertido", "Nueva base"]),
    (2, 1, 1): ("flow", ["Capital inicial", "Tasa fija", "Interés simple"]),
    (2, 1, 2): ("flow", ["Saldo anterior", "Interés del periodo", "Nuevo saldo"]),
    (2, 1, 3): ("flow", ["Capital inicial × (1 + tasa)^periodos", "Tasa y periodo compatibles"]),
    (2, 2, 0): ("flow", ["72 ÷ tasa anual", "Años aproximados", "Duplicación hipotética"]),
    (1, 1, 9): ("flow", ["Al cobrar", "Ahorro primero", "Gasto disponible"]),
    (1, 4, 1): ("concepts", ["Acreedor", "Saldo", "Tasa y vencimiento"]),
    (1, 6, 11): ("flow", ["Gastos esenciales", "Reserva inicial", "Aporte y revisión"]),
    (1, 7, 5): ("concepts", ["Prima", "Deducible", "Límite y exclusiones"]),
    (1, 2, 3): ("concepts", ["Necesidad", "Frecuencia", "Posibilidad de ajuste"]),
    (3, 2, 2): ("concepts", ["Rendimiento esperado", "Pérdida posible", "Liquidez y plazo"]),
    (3, 1, 1): ("concepts", ["Ahorro · liquidez", "Inversión · horizonte", "Especulación · precio"]),
    (3, 1, 2): ("concepts", ["Consumo · uso actual", "Inversión · valor productivo"]),
    (3, 1, 3): ("flow", ["Intereses", "Dividendos", "Cambio de valor"]),
    (3, 1, 4): ("flow", ["Pérdida posible", "Capital expuesto", "Necesidades protegidas"]),
    (3, 1, 5): ("flow", ["Acceso al dinero", "Precio de salida", "Plazo de retiro"]),
    (3, 3, 6): ("concepts", ["Efectivo · disponibilidad", "Bono · deuda del emisor", "Acción · participación"]),
    (3, 6, 2): ("concepts", ["$2,000 · uso en 1 año", "$2,000 · uso en 20 años", "Plazo distinto · riesgo distinto"]),
    (3, 6, 8): ("flow", ["Meta con fecha fija", "$2,000 disponibles al vencimiento", "No depender de vender tras una caída"]),
    (3, 4, 10): ("concepts", ["Comisión", "Método de réplica", "Liquidez y condiciones"]),
    (3, 10, 9): ("flow", ["Meta", "Reserva", "Capital invertible"]),
    (4, 4, 6): ("concepts", ["Plantilla · $15 una vez", "Software · $15 cada mes", "Soporte y actualización"]),
    (4, 10, 2): ("flow", ["Semana 1 · entrevistas", "Semana 2 · prueba", "Semana 3 · página", "Semana 4 · revisión · tope $200"]),
}

def m35_board(module, lesson, index, title, concept, action, say, official_title):
    heading = official_title if index == 0 else title
    action = action.strip().rstrip(".")
    keyed = M35_KEY_MAP.get((module, lesson, index))
    if keyed:
        kind, labels = keyed
        visual = flow(labels, say) if kind == "flow" else cards(labels, say)
        return f"<div class='big'>{esc(heading)}</div>{visual}"
    if re.search(r"^\$?\d[\d,.]*\s*[:：]", action) or ("caso" in norm(title) and ":" in action):
        visual = case_visual(title, action, say, say)
    elif "→" in action:
        visual = flow([part.strip() for part in action.split("→")], say)
    elif re.search(r"(?:=|\b\d+\s*[−+×÷/]\s*\d+|\b\d+\s*%)", action):
        visual = formula(action, say)
    elif re.search(r"\$\s?\d|\d+\s*(?:USD|por ciento|%)", action, re.I):
        visual = case_visual(title, action, say, say)
    elif "+" in action:
        visual = flow([part.strip() for part in action.split("+")], say)
    elif re.search(r"\b(?:o|frente a|vs\.?)\b|[,;]", action, re.I):
        lead, sep, tail = action.partition(":")
        phrase = tail if sep and len(tail) > 4 else action
        items = [part.strip() for part in re.split(r",|\s+o\s+|\s+frente a\s+|\s+vs\.?\s+|;", phrase, flags=re.I) if part.strip()]
        visual = cards(items[:4], say)
    else:
        # Use the authored board key as a complete note; never cut words from a sentence.
        visual = f"<div class='insight'>{esc(action or concept or title)}</div>"
    return f"<div class='big'>{esc(heading)}</div>{visual}"

M12_EXAMPLES = {
    (1, 2, 10): ("Cierre mensual", ["Factura anual $120 → reserva $10/mes", "Aporte a ahorro $100", "Disponible después de reservas $90"]),
    (1, 3, 10): ("Ingreso neto $1,400", ["Necesidades · 58% · $812", "Deseos · 22% · $308", "Ahorro/deuda · 20% · $280"]),
    (1, 4, 6): ("Dos métodos", ["Bola de nieve · saldo menor primero", "Avalancha · tasa mayor primero", "$200 al 8% frente a $1,000 al 24%"]),
    (1, 4, 10): ("Deuda total $1,350", ["Mínimos $180/mes", "Capacidad $260 · extra $80", "Avalancha: $300 al 25%", "Nieve: $150 al 5%"]),
    (1, 5, 10): ("Precio $900", ["6 cuotas promocionales", "Cargo de apertura", "Tasa alta si queda saldo", "Comparar costo total antes de firmar"]),
    (1, 8, 10): ("Meta $1,050 · 10 meses", ["Saldo actual $200", "Faltan $850 · $85/mes", "Capacidad $60/mes", "Beca posible $200"]),
    (1, 9, 10): ("Oferta: $1,000 · vence en 1 hora", ["Pausa", "Verificar proveedor", "Comparar programa y reembolso", "Decidir sin presión"]),
    (1, 10, 10): ("Flujo: $1,500 − $1,320 = $180", ["Tarjeta · saldo $700", "Reserva · $100", "Formación · $600 / 12 meses", "Orden: liquidez → deuda → meta"]),
    (2, 1, 9): ("Capital $1,000 · 5% · 3 años", ["Simple · $1,150", "Compuesto · $1,157.63", "Diferencia · $7.63 antes de costos"]),
    (2, 2, 8): ("Dos tasas · misma regla", ["4% → 18 años aprox.", "10% → poco más de 7 años", "La tasa alta no elimina el riesgo"]),
    (2, 2, 10): ("Regla mental: 72 ÷ tasa", ["4% → 18 años", "10% → 7.2 años", "6% → 12 años", "3% → 24 años"]),
    (2, 3, 9): ("Meta $300 · 6 meses", ["Aporte base · $50/mes", "Mes 3 · saldo $120", "Faltan $180 · nuevo aporte $60/mes"]),
    (2, 4, 9): ("Dos metas de $1,000", ["Factura · 4 meses · liquidez", "Ahorro · 3 años · comparar plazo", "Mismo monto, distinto propósito"]),
    (2, 5, 9): ("Meta actual · $500", ["Inflación 3% → $515", "Inflación 4% → $520", "Rendimiento neto 3% → $515", "Revisar la brecha"]),
    (2, 6, 10): ("Orden P2P", ["Pago de tercero → detener", "Canal externo → no continuar", "Confirmar fondos en cuenta", "Reportar por vía oficial"]),
    (2, 7, 9): ("Ciclo · capital $500", ["Margen bruto +$5", "Transferencia −$2", "Retiro −$1", "Neto $2 · ciclo de 2 horas"]),
    (2, 8, 10): ("Comprobante · $800", ["Captura ≠ fondos recibidos", "Verificar saldo bancario", "No liberar bajo presión", "Escalar por canal oficial"]),
    (2, 9, 8): ("Dos metas · dos plazos", ["Reparación $400 / 8 meses = $50/mes", "Estudios $2,000 / 4 años", "Fondo próximo · acceso", "Fondo lejano · revisar opciones"]),
    (2, 10, 11): ("Plan revisable", ["Meta + fecha", "Aporte sostenible", "Cuenta y condiciones", "Revisión + límite de pausa"]),
}

def manual_case_board(title, details, say):
    value, labels = details
    cue = cue_for(value, say)
    header = f"<div class='case-value' data-at='{cue}'>{esc(value)}</div>"
    return header + cards(labels, say)

def m12_board(module, lesson, index, step, official_title):
    title = official_title if index == 0 else step.get("title", f"Paso {index+1}")
    say = step.get("say", "")
    old = step.get("board", "")
    formulas = re.findall(r"<div\b[^>]*class=['\"]formula['\"][^>]*>(.*?)</div>", old, re.I | re.S)
    clean_formula = html.unescape(re.sub(r"<[^>]+>", "", formulas[0])).strip() if formulas else ""
    is_real_formula = bool(clean_formula and len(clean_formula) <= 90 and re.search(r"(?:=|→|[−+×÷/]\s*\d|\d\s*[−+×÷/]|%)", clean_formula))
    manual = M12_EXAMPLES.get((module, lesson, index))
    if manual:
        return f"<div class='big'>{esc(title)}</div>" + manual_case_board(title, manual, say)
    step_title = step.get("title", title)
    normalized_title = norm(step_title)
    visual = ""
    if is_real_formula:
        if "→" in clean_formula and not re.search(r"=|[−+×÷/]", clean_formula):
            visual = flow([part.strip() for part in clean_formula.split("→")], say)
        else:
            visual = formula(clean_formula, say)
    elif re.search(r"\b50\s*/\s*30\s*/\s*20\b", title + " " + say):
        visual = "<div class='allocation'>" + "".join(node(x, say) for x in ("50% · necesidades", "30% · deseos", "20% · ahorro y deuda")) + "</div>"
    else:
        # These are board-specific relationships, not excerpts from the lecture.
        if "tanque" in normalized_title:
            selected, kind = ["Ingresos", "Tanque / saldo", "Gastos"], "flow"
        elif "bola de nieve" in normalized_title:
            selected, kind = ["Menor saldo", "Pagar primero", "Liberar cuota"], "flow"
        elif "avalancha" in normalized_title:
            selected, kind = ["Mayor tasa", "Pagar primero", "Reducir intereses"], "flow"
        elif "tipo" in normalized_title and "ingreso" in normalized_title:
            selected, kind = ["Trabajo", "Negocio", "Capital"], "concepts"
        elif "pagate a ti primero" in normalized_title:
            selected, kind = ["Cobro recibido", "Ahorro automático", "Gasto disponible"], "flow"
        elif "formula paso a paso" in normalized_title:
            selected, kind = ["Capital inicial", "Tasa por periodo", "Número de periodos"], "flow"
        elif "caso comparativo" in normalized_title and module == 2 and lesson == 5:
            selected, kind = ["Precio de hoy", "Inflación", "Costo futuro"], "flow"
        elif "inventario completo" in normalized_title:
            selected, kind = ["Acreedor", "Saldo", "Tasa y pago mínimo"], "concepts"
        elif "clasificar" in normalized_title:
            selected, kind = ["Necesario", "Fijo", "Ajustable"], "concepts"
        elif "calendario" in normalized_title and ("cobro" in normalized_title or "pago" in normalized_title):
            selected, kind = ["Fecha de cobro", "Fecha de pago", "Saldo disponible"], "flow"
        elif "flujo neto" in normalized_title:
            selected, kind = ["Entradas", "Salidas", "Flujo neto"], "flow"
        elif "saldo no" in normalized_title:
            selected, kind = ["Saldo actual", "Movimientos del periodo", "Flujo neto"], "flow"
        elif "ingresos variables" in normalized_title:
            selected, kind = ["Ingreso variable", "Gastos esenciales", "Reserva"], "flow"
        elif "patrones" in normalized_title or "anomalia" in normalized_title:
            selected, kind = ["Patrón", "Desvío", "Revisión"], "flow"
        elif "errores" in normalized_title and ("registrar" in normalized_title or "registro" in normalized_title):
            selected, kind = ["Monto", "Fecha", "Categoría"], "concepts"
        elif "rutina semanal" in normalized_title:
            selected, kind = ["Registrar", "Conciliar", "Ajustar"], "flow"
        elif "gastos fijos" in normalized_title or "fijos, variables" in normalized_title:
            selected, kind = ["Fijos", "Variables", "Discrecionales"], "concepts"
        elif "bruto, neto" in normalized_title:
            selected, kind = ["Bruto", "Deducciones", "Neto disponible"], "flow"
        elif "ingreso" in normalized_title and "gasto" in normalized_title:
            selected, kind = ["Ingresos", "Gastos", "Flujo neto"], "flow"
        elif any(word in normalized_title for word in ("simple", "compuesto", "regla del 72", "tasa efectiva")) and module == 2:
            selected, kind = ["Capital inicial", "Tasa por periodo", "Tiempo"], "flow"
        elif any(word in normalized_title for word in ("caso", "practica", "comparar", "calcular", "ejemplo", "paso a paso", "proyeccion")):
            visual = case_visual(step_title, step_title, say, say)
            selected, kind = None, ""
        else:
            # Topic families provide a visual scaffold grounded in the lesson's own vocabulary.
            mapping = [
                (("deuda", "credito", "puntaje"), ["Saldo", "Tasa", "Pago puntual"]),
                (("ahorro", "aporte", "meta", "fondo"), ["Meta", "Aporte", "Plazo"]),
                (("interes", "inflacion", "tasa"), ["Capital", "Tasa", "Tiempo"]),
                (("riesgo", "seguro", "proteccion"), ["Riesgo", "Impacto", "Cobertura"]),
                (("presupuesto", "flujo"), ["Ingreso", "Asignación", "Saldo"]),
                (("habito", "sesgo", "decision"), ["Señal", "Pausa", "Regla"]),
            ]
            selected = next((nodes for keys, nodes in mapping if any(key in normalized_title for key in keys)), None)
            kind = "flow" if selected else "concepts"
            if not selected:
                selected = tags(title, 4)
        if selected:
            visual = flow(selected, say) if kind == "flow" else cards(selected, say)
    if not visual:
        visual = f"<div class='insight'>{esc(title)}</div>"
    return f"<div class='big'>{esc(title)}</div>{visual}"

def main():
    count = 0
    for module in range(1, 6):
        official_lessons = COURSE[module-1]["lessons"]
        for lesson, official_title in enumerate(official_lessons, 1):
            path = ROOT / f"m{module:02d}" / f"l{lesson:02d}.json"
            data = json.loads(path.read_text(encoding="utf-8"))
            for index, step in enumerate(data.get("steps", [])):
                if module <= 2:
                    step["board"] = m12_board(module, lesson, index, step, official_title)
                else:
                    stages = C34.STEP_DATA[module][lesson-1] if module in (3,4) else M5_STAGES[lesson]
                    stage_title, _concept, action = stages[index]
                    step["board"] = m35_board(module, lesson, index, stage_title, _concept, action,
                                               step.get("say", ""), official_title)
            path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            count += len(data.get("steps", []))
    print(f"Pizarras didácticas reconstruidas: {count} etapas de M1–M5.")

if __name__ == "__main__":
    main()

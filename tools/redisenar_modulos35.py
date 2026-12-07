#!/usr/bin/env python3
"""Reescribe M3–M5 con un hilo de caso, explicación aplicada y pizarras de apuntes.

Las definiciones, ejemplos y decisiones específicas provienen de las fichas
pedagógicas existentes en crear_modulos34.py y crear_modulos57.py.
"""
from __future__ import annotations
import html, importlib.util, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "app" / "content"
TOOLS = Path(__file__).resolve().parent
TRANSITIONS = [
    "La situación nos deja una pregunta central.",
    "Empecemos por el concepto.",
    "Con esa base, observemos una distinción importante.",
    "Ahora veamos cómo se calcula.",
    "Sigamos el proceso con los datos del caso.",
    "El resultado por sí solo no cuenta toda la historia.",
    "Comparemos las opciones con el mismo criterio.",
    "Cambiemos un supuesto y observemos qué se modifica.",
    "Pongamos este razonamiento a prueba con un caso.",
    "Hay una confusión frecuente que conviene despejar.",
    "Con estas piezas, ya podemos decidir con criterio.",
    "Para cerrar, resumamos qué cambia en la práctica.",
]
SUPPORTS = [
    "Anota la decisión pendiente y el objetivo de quien la toma; evalúa cada dato por su utilidad y no solo porque parezca importante.",
    "Relaciona el término con una situación observable y explica qué lo distingue de la etapa anterior usando un ejemplo sencillo del caso.",
    "Antes de calcular, separa hechos, estimaciones y preguntas abiertas; una suposición no se convierte en evidencia por escribirla con precisión.",
    "Elige el método adecuado, nombra las unidades y sustituye los datos disponibles; si falta información, dilo en vez de inventarla.",
    "Repite el procedimiento con los datos del caso y muestra cada operación; otra persona debería poder revisar y reproducir tu resultado.",
    "Interpreta qué significa el resultado para la decisión original, qué no permite concluir y qué dato adicional cambiaría la respuesta.",
    "Compara alternativas con el mismo objetivo, periodo y restricciones; una opción no es mejor solo porque muestre una cifra mayor.",
    "Modifica un supuesto cada vez y vuelve a calcular; observa qué conclusión resiste el cambio y cuál depende de una estimación frágil.",
    "Resuelve primero sin mirar la pauta y escribe tu razonamiento; después compara el procedimiento, no solo si coincidió la respuesta final.",
    "Busca el error más probable: unidad incorrecta, costo omitido, causa supuesta o plazo incompatible; corrige el razonamiento con evidencia.",
    "Resume el criterio de decisión en una frase verificable y señala cuándo convendría detenerse, revisar datos o cambiar de alternativa.",
    "Define una acción pequeña, una fecha y una evidencia que revisarás; con esa observación podrás continuar la siguiente clase con contexto.",
]


def import_module(filename: str, name: str):
    spec = importlib.util.spec_from_file_location(name, TOOLS / filename)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module

C34 = import_module("crear_modulos34.py", "lesson_specs_34")
C57 = import_module("crear_modulos57.py", "lesson_specs_57")
COURSE = json.loads((ROOT / "curso.json").read_text(encoding="utf-8"))["modules"]

# M5 usa un recorrido distinto en cada clase; no reutilizamos los mismos títulos
# de etapa para hablar de temas diferentes.
M5_STAGES = {
1: [
("Cliente y necesidad", "Antes de proyectar ventas, precisa quién compra, qué tarea necesita resolver y cómo la resuelve hoy.", "Persona + tarea + problema observado"),
("Propuesta entregable", "Describe el resultado que sí puedes entregar y separa ese resultado de lo que depende de factores externos.", "Promesa = resultado que puedes cumplir"),
("Ingresos cobrados", "Distingue una venta acordada de dinero efectivamente recibido; una factura pendiente no paga los costos de hoy.", "Venta ≠ efectivo en caja"),
("Costos por venta", "Agrupa comisiones, devoluciones, materiales y soporte por unidad para saber cuánto cuesta servir una venta.", "Margen = precio − costo variable"),
("Flujo del mes", "En el caso, entran 1,000 dólares y salen 700 de costos más 500 de una factura anterior; el flujo del mes baja 200.", "1,000 − 700 − 500 = −200 USD"),
("Ganancia y caja", "La factura de 500 corresponde a una obligación previa; el movimiento de caja ocurre ahora, aunque la venta se haya reconocido en otro periodo.", "Ganancia ≠ saldo de caja"),
("Calendario de pagos", "Anota cuándo cobras, cuándo se liquida el procesador y cuándo vencen proveedores; el desfase determina el capital de trabajo.", "Cobro → liquidación → pago"),
("Punto de equilibrio", "Divide gastos fijos entre margen por unidad para estimar cuántas ventas cubren esos gastos, sin asumir que el mercado comprará ese volumen.", "Unidades de equilibrio = costos fijos ÷ margen"),
("Prueba de sensibilidad", "Recalcula el caso si una factura se adelanta o una venta se retrasa; observa cuánta caja necesitas para mantener la operación.", "Prueba: retraso de cobro"),
("Registro de operaciones", "Concilia ventas, liquidaciones, tarifas y reembolsos con el estado de cuenta para explicar cada diferencia.", "Venta ↔ procesador ↔ banco"),
("Lectura para decidir", "Un negocio puede mostrar margen positivo y aun así quedarse sin efectivo por fechas mal coordinadas o pagos acumulados.", "Margen + calendario + reserva"),
("Rutina de revisión", "Cada semana actualiza cuentas por cobrar, pagos próximos y saldo disponible; decide primero qué gasto y compromiso protege el negocio.", "Revisar caja antes de comprometer")],
2: [
("Etapas del recorrido", "Un embudo ordena el camino desde que una persona descubre una oferta hasta que compra y recibe el producto.", "Descubre → evalúa → compra → usa"),
("Denominador correcto", "Cada tasa usa como base a las personas que llegaron a esa etapa; cambiar el denominador distorsiona la comparación.", "Tasa = siguiente etapa ÷ etapa actual"),
("Conversión inicial", "De 500 visitas pertinentes, 50 solicitan información; eso equivale a 10 por ciento de conversión a interés.", "50 ÷ 500 = 10%"),
("Conversión a compra", "Si 20 inician el pago y 10 lo completan, la conversión de pago es 50 por ciento; el total de visitas a compra es 2 por ciento.", "10 ÷ 20 = 50%; 10 ÷ 500 = 2%"),
("Detectar el cuello", "Compara cada etapa con su periodo anterior para localizar dónde se pierde más gente, sin asumir de inmediato por qué ocurre.", "Visitas → interés → pago"),
("Investigar la causa", "Revisa mensajes, precio, errores móviles, métodos de pago y dudas de soporte; conversa con usuarios para comprobar la causa antes de cambiar todo.", "Dato de caída + causa comprobable"),
("Prueba de mejora", "Cambia un elemento por vez, como claridad del precio, y conserva una versión de comparación para interpretar el resultado.", "Una prueba = una variable principal"),
("Calidad de las ventas", "Una conversión mayor no basta si también aumentan cancelaciones, devoluciones o reclamos; mide qué ocurre después de pagar.", "Compra + uso + reembolso"),
("Seguimiento respetuoso", "Envía información útil solo con base legal y consentimiento apropiado; facilita detener mensajes y evita presión artificial.", "Consentimiento + utilidad + salida"),
("Tamaño y periodo", "Registra fechas, cantidad de visitas y fuente; una muestra pequeña cambia mucho con unas pocas compras.", "Muestra + periodo + fuente"),
("Decisión del embudo", "Elige la etapa con mayor fricción comprobada y define qué cambio esperarías ver, junto con una señal para revertirlo.", "Problema medido → prueba → revisión"),
("Práctica de la semana", "Calcula las tasas con datos reales o simulados, anota denominadores y explica qué investigarías antes de aumentar publicidad.", "Tasa por etapa, no visitas totales")],
3: [
("Moneda de la venta", "Registra el precio mostrado, la moneda cobrada y la moneda que finalmente llega a la cuenta.", "Precio cobrado ≠ monto liquidado"),
("Tarifa del proveedor", "Una venta de 100 dólares con una tarifa de 3 deja 97 antes de conversión, retenciones o cargos adicionales.", "100 − 3 = 97 USD"),
("Tipo de cambio", "Si el proveedor convierte moneda, identifica tasa, fecha, margen cambiario y momento en que fija el valor.", "Monto local = neto × tipo de cambio"),
("Tiempo de liquidación", "La autorización confirma una operación, pero la liquidación puede ocurrir días después y afectar el efectivo disponible.", "Autorizado → pendiente → liquidado"),
("Reembolsos y contracargos", "Reserva el costo de devoluciones y revisa quién retiene fondos cuando existe una disputa.", "Venta neta = cobro − devolución − cargos"),
("Disponibilidad por país", "Confirma que el proveedor permita abrir cuenta, recibir pagos y retirar fondos desde el país del negocio.", "País + moneda + método de retiro"),
("Verificación y documentos", "Prepara identidad, domicilio, beneficiarios y evidencia comercial coherente con la actividad declarada.", "Identidad + actividad + origen"),
("Conciliar cada cobro", "Vincula pedido, tarifa, liquidación y depósito; registra fecha y moneda para no contar dos veces una venta.", "Pedido ↔ pasarela ↔ banco"),
("Comparar costo total", "Compara porcentaje, cargo fijo, conversión, tiempo de liquidación, reservas y soporte bajo el mismo monto de venta.", "Costo total por venta"),
("Prueba antes de lanzar", "Haz una transacción de prueba de bajo monto y sigue el recorrido hasta el banco, incluido un reembolso controlado.", "Prueba → liquidación → conciliación"),
("Explicar la opción", "Elige el proveedor que cubra el mercado y flujo de cobros con costos y tiempos comprendidos, no solo el anuncio de tarifa.", "Cobertura + costo + acceso"),
("Lista operativa", "Guarda condiciones, contactos de soporte y pasos para reconciliar, reembolsar y cambiar de proveedor.", "Procedimiento documentado")],
4: [
("Separar movimientos", "Ordena las operaciones por ventas, costos, gastos, activos, deudas y movimientos de propietarios.", "Operación ≠ aporte del dueño"),
("Ingresos y cobros", "Registra qué venta corresponde a cada factura y si ya se cobró; una cuenta por cobrar no es efectivo recibido.", "Venta → factura → cobro"),
("Costos y gastos", "Relaciona cada costo con su comprobante, propósito y periodo; revisa reglas locales antes de clasificarlo fiscalmente.", "Monto + fecha + comprobante"),
("Activo o gasto", "Una computadora de 900 dólares puede usarse varios años; el pago sale hoy, pero su tratamiento contable depende de política y norma aplicable.", "Pago hoy ≠ gasto completo hoy"),
("Cuentas por pagar", "Registra obligaciones, proveedor y vencimiento aunque todavía no se hayan pagado; así proyectas caja y evitas omisiones.", "Factura pendiente + fecha de pago"),
("Conciliación bancaria", "Compara libro y banco, identifica tarifas, depósitos en tránsito y cargos duplicados, y explica cada diferencia.", "Saldo libro − diferencias = saldo conciliado"),
("Resultado del periodo", "Compara ingresos y costos del periodo bajo la base contable utilizada; no confundas utilidad con dinero disponible.", "Ingresos − costos del periodo"),
("Documentos de respaldo", "Conecta cada importe con factura, recibo, contrato o nota de ajuste y conserva una secuencia que otra persona pueda revisar.", "Cifra ↔ documento ↔ propósito"),
("Cierre mensual", "Define una fecha de corte, registra movimientos pendientes y compara el periodo con el anterior usando las mismas categorías.", "Corte + clasificación + revisión"),
("Detectar variaciones", "Si sube un gasto, busca el comprobante y la causa: más volumen, precio mayor, error o pago excepcional.", "Variación = actual − anterior"),
("Reporte útil", "Resume ventas, costos, caja, deudas y pendientes con definiciones constantes; cada cifra debe mostrar periodo y fuente.", "Indicador + periodo + fuente"),
("Práctica de cierre", "Elige una cuenta, concíliala y documenta dos diferencias o confirma que no hay ninguna.", "Conciliar, explicar y archivar")],
5: [
("Cuentas separadas", "Usa cuentas y medios de pago distintos para que los movimientos personales no se mezclen con ventas y costos del negocio.", "Una cuenta por propósito"),
("Aporte del propietario", "Los 200 dólares transferidos por la dueña son un aporte o préstamo según su acuerdo, no una venta a un cliente.", "Aporte ≠ ingreso por venta"),
("Retiros y pagos", "Registra retiros del dueño por separado de gastos operativos y conserva el motivo y aprobación correspondiente.", "Retiro ≠ costo del negocio"),
("Compras con fondos", "Antes de pagar una compra, identifica quién la usa, a qué actividad pertenece y qué comprobante la respalda.", "Uso + titular + comprobante"),
("Registro de transferencias", "Documenta fecha, cuenta de origen, destino, moneda y clasificación para cada movimiento entre persona y negocio.", "Origen → destino → motivo"),
("Conciliar ambos lados", "Compara el registro personal y el de la entidad para confirmar que una transferencia no aparezca duplicada ni como ingreso.", "Una transferencia, dos registros"),
("Gobierno y autorización", "Define quién puede mover fondos, aprobar pagos y consultar saldos; limita accesos al personal que los necesita.", "Permiso mínimo + evidencia"),
("Impuestos y forma legal", "La clasificación fiscal depende de entidad y jurisdicción; consulta el tratamiento de aportes, préstamos y distribuciones.", "Clasificación según forma y ley"),
("Caso de 200 dólares", "La transferencia cubre una factura: registra el movimiento y la factura por separado, y luego concilia el pago.", "$200 aporte → pago de factura"),
("Control de gastos", "Establece límites de compra y autorización para que gastos personales no pasen desapercibidos dentro de la operación.", "Límite + autorización + recibo"),
("Revisión mensual", "Busca pagos cruzados, cargos personales, transferencias sin concepto y comprobantes faltantes; corrige con una nota trazable.", "Excepción → explicación → ajuste"),
("Hábito financiero", "Al cerrar la semana, clasifica movimientos y separa cualquier uso personal antes de preparar el cierre del negocio.", "Separar primero; conciliar después")],
6: [
("Tarea antes de herramienta", "Describe el proceso manual, quién lo realiza, cuánto tarda y en qué punto ocurren errores antes de buscar software.", "Problema medido → herramienta"),
("Requisitos reales", "Prioriza funciones necesarias y define qué información debe entrar, quién puede verla y qué resultado debe salir.", "Entrada → regla → salida"),
("Costo total", "Suma suscripción, configuración, capacitación, integración, comisiones y tiempo de mantenimiento.", "Costo total = licencia + operación"),
("Seguridad y acceso", "Usa permisos por función, autenticación segura y revisiones de acceso cuando una persona deja el equipo.", "Acceso mínimo necesario"),
("Prueba pequeña", "Conecta primero un flujo de bajo riesgo y compara resultados automáticos con una revisión manual.", "Piloto + comparación manual"),
("Errores y excepciones", "Ensaya pagos duplicados, correo fallido y pérdida de conexión; registra quién detecta y corrige cada caso.", "Error detectado → responsable → arreglo"),
("Datos y exportación", "Comprueba si puedes exportar registros en un formato utilizable y cuánto tiempo conserva la plataforma la información.", "Datos portables + respaldo"),
("Ruta manual", "Define cómo operar temporalmente si la herramienta deja de funcionar, sin exponer datos ni perder pedidos.", "Alternativa manual documentada"),
("Tiempo recuperado", "Compara tiempo de gestión antes y después, incluyendo corrección de fallos y atención al cliente.", "Ahorro neto = tiempo útil − soporte"),
("Rentabilidad de automatizar", "Contrasta el valor del tiempo recuperado con suscripción, implementación y errores durante el mismo periodo.", "Beneficio neto = ahorro − costo"),
("Elegir y documentar", "Selecciona la opción que resuelve el cuello medido, con contrato, responsable y salida clara si deja de convenir.", "Necesidad + costo + salida"),
("Revisión trimestral", "Cada trimestre confirma que la herramienta siga siendo útil, segura, accesible y compatible con el volumen actual.", "Medir, revisar, ajustar")],
7: [
("Resultado esperado", "Describe el entregable verificable, no solo una lista de horas o actividades.", "Resultado + criterio de aceptación"),
("Alcance y límites", "Especifica qué incluye, qué no incluye, cuántas revisiones hay y qué cambios requieren nuevo acuerdo.", "Incluye / excluye / revisiones"),
("Precio y calendario", "El acuerdo por cinco diseños a 250 dólares equivale a 50 por diseño si todos tienen el mismo alcance.", "$250 ÷ 5 = $50 por diseño"),
("Hitos de entrega", "Divide el trabajo en fechas y entregas parciales para detectar retrasos antes del vencimiento final.", "Borrador → revisión → entrega"),
("Responsabilidades", "Define qué información proporciona cada parte, quién responde y quién aprueba el resultado.", "Responsable + fecha + aprobación"),
("Derechos y licencias", "Acuerda quién conserva derechos, qué licencia se concede y cuándo ocurre la transferencia, según ley aplicable.", "Autoría + licencia + uso"),
("Clasificación laboral", "La relación depende de hechos, control y normas locales; el nombre del contrato no decide por sí solo.", "Hechos de trabajo antes de etiqueta"),
("Calidad y aceptación", "Prueba el entregable con criterios acordados y registra correcciones concretas en vez de comentarios vagos.", "Criterio → prueba → aceptación"),
("Pago y evidencia", "Relaciona cada pago con hito completado, factura o recibo y aprobación documentada.", "Pago ↔ hito ↔ comprobante"),
("Delegar sin perder control", "Entrega autoridad suficiente para el trabajo y conserva acceso a documentos, resultados y decisiones críticas.", "Autonomía + límites claros"),
("Retroalimentación", "Compara plazo, calidad, costo y comunicación con lo acordado; define mejoras para la próxima colaboración.", "Acuerdo frente a resultado"),
("Decisión de continuidad", "Renueva, ajusta o finaliza según resultados, necesidades y obligaciones laborales aplicables.", "Evaluar antes de renovar")],
8: [
("Definir la métrica", "Elige una medida conectada con una decisión: costo por cliente, conversión, margen o retención.", "Métrica = pregunta que ayuda a decidir"),
("Costo de adquisición", "Con 300 dólares de campaña y 15 clientes nuevos, el costo observado es 20 por cliente.", "CAC = 300 ÷ 15 = 20 USD"),
("Tasa de conversión", "Divide compras completadas por visitas pertinentes del mismo periodo y fuente.", "Conversión = compras ÷ visitas"),
("Margen por cliente", "Resta costos variables y tarifas del ingreso cobrado antes de calcular cuánto aporta a costos fijos.", "Margen = ingreso − costo variable"),
("Recuperar adquisición", "Compara el margen generado por el cliente con el costo de adquirirlo y el tiempo de recuperación.", "Recuperación = CAC ÷ margen periódico"),
("Retención y cancelación", "Mide cuántos clientes siguen usando o renovando en un periodo comparable, con una definición estable.", "Retención = activos al cierre ÷ base inicial"),
("Reembolsos y calidad", "Una venta que luego se devuelve no debe contarse como ingreso neto sin explicar el ajuste.", "Ventas netas = cobros − devoluciones"),
("Periodo y denominador", "Toda tasa necesita una base, una fuente y un intervalo; anótalos junto a la cifra.", "Número + denominador + fechas"),
("Lectura de tendencias", "Compara varios periodos y revisa cambios de canal, precio o volumen antes de atribuir una causa.", "Tendencia ≠ causa demostrada"),
("Tablero mínimo", "Limita el panel a métricas que provocan una acción y asigna una persona responsable de cada dato.", "Métrica → responsable → acción"),
("Límites de uso", "No optimices una cifra si deteriora soporte, margen, privacidad o experiencia del comprador.", "Resultado + calidad + costo"),
("Ritual semanal", "Revisa el tablero cada semana, anota una decisión y el dato que comprobará si funcionó.", "Medir → decidir → comprobar")],
9: [
("Demanda y capacidad", "Antes de buscar más pedidos, estima cuántos puedes entregar manteniendo plazo y calidad.", "Capacidad disponible por semana"),
("Cambio de volumen", "El caso sube de 20 a 80 pedidos semanales: la demanda se multiplica por cuatro, no necesariamente la capacidad.", "80 ÷ 20 = 4×"),
("Encontrar el cuello", "Mide dónde se acumula trabajo: producción, pagos, entrega o soporte.", "Cuello = etapa con espera creciente"),
("Estandarizar el proceso", "Documenta pasos, criterios y excepciones para que una tarea repetible no dependa de memoria.", "Entrada → proceso → control → salida"),
("Proteger calidad", "Define una muestra de revisión y errores tolerables antes de elevar el volumen.", "Calidad = entregas correctas ÷ total"),
("Caja para crecer", "Proyecta pagos adelantados, inventario, nómina y tiempo hasta cobrar las ventas adicionales.", "Caja necesaria = salidas antes del cobro"),
("Soporte al cliente", "Calcula casos por pedido y tiempo de respuesta; agrega personal o autoservicio solo si mantiene solución efectiva.", "Pedidos × tasa de consultas"),
("Proveedor y continuidad", "Comprueba capacidad del proveedor y alternativa ante retrasos antes de prometer fechas.", "Proveedor principal + respaldo"),
("Experimento gradual", "Aumenta un canal o volumen en pasos medibles y compara costo, calidad y devoluciones.", "Lote pequeño → medición → escala"),
("Señales de pausa", "Pausa si suben errores, retrasos, reembolsos o necesidad de deuda sin margen suficiente.", "Umbral de calidad y caja"),
("Revisión del crecimiento", "Compara resultados con límites previos y corrige el proceso antes de aumentar otra vez.", "Crecimiento sostenible = demanda + capacidad"),
("Plan de mejora", "Elige un cuello de botella, asigna responsable y mide durante una semana el efecto del cambio.", "Un cuello, una prueba, una semana")],
10: [
("Objetivo de 90 días", "Convierte la estrategia en un resultado observable al final del trimestre y define la línea de partida.", "Meta + punto de partida"),
("Tres hitos", "Divide el periodo en preparación, prueba y revisión para detectar desvíos antes del cierre.", "Días 1–30 → 31–60 → 61–90"),
("Responsables", "Cada tarea necesita una persona que la ejecute y otra forma de escalar una decisión bloqueada.", "Tarea + responsable + fecha"),
("Presupuesto", "Separa costos de lanzamiento, operación, cobros, soporte y reserva para reembolsos.", "Presupuesto = costo + margen de contingencia"),
("Proceso de venta", "Dibuja cómo una persona conoce, evalúa, paga y recibe el producto; prueba cada traspaso.", "Descubre → compra → recibe"),
("Control de caja", "Proyecta entradas y salidas semanales y conserva efectivo para obligaciones próximas.", "Saldo inicial + entradas − salidas"),
("Métrica de avance", "Selecciona una medida por hito con denominador, fuente y fecha de corte.", "Indicador + fuente + periodo"),
("Cumplimiento y permisos", "Lista requisitos de venta, privacidad, impuestos y propiedad intelectual que correspondan al producto y lugar.", "Requisito + autoridad + vencimiento"),
("Prueba de canal", "Asigna tope de gasto y criterio de éxito antes de iniciar la campaña.", "Experimento: presupuesto y umbral"),
("Riesgo operativo", "Define qué harás si falla el proveedor, se retrasa el cobro o aumenta el soporte.", "Riesgo → respuesta → responsable"),
("Revisión semanal", "Compara plan y resultado, registra la diferencia y decide si continuar, ajustar o pausar.", "Plan y resultado → decisión"),
("Primeros siete días", "Empieza con una tarea verificable, una fecha y una cifra base; reserva la revisión del primer viernes.", "Acción + fecha + evidencia")],
}


M5_DEPTH = {
1: [
"En marzo, los mil dólares cobrados no equivalen automáticamente a ganancia. Los setecientos de costos y la factura anterior de quinientos consumen mil doscientos de caja: por eso el saldo del periodo cae doscientos, aunque parte de esa factura pertenezca a otra venta.",
"Para decidir si el negocio puede pagar a tiempo, dibuja cada cobro y vencimiento en un calendario semanal. La ganancia describe un resultado del periodo; la caja disponible indica si hoy puedes cubrir nómina, proveedores y obligaciones próximas.",
],
2: [
"Con quinientas visitas, cincuenta solicitudes de información equivalen al diez por ciento; veinte inicios de pago son el cuarenta por ciento de esas solicitudes, y diez compras son la mitad de quienes iniciaron el pago. El embudo completo convierte dos por ciento de visitas en compras.",
"Estas tasas localizan dónde investigar, pero no revelan por sí solas la causa ni prueban que una campaña produjo la venta. Conserva periodo, canal y denominador; cambia un elemento y revisa también cancelaciones, reembolsos y calidad de clientes.",
],
3: [
"En una venta de cien dólares, una tarifa de tres deja noventa y siete antes del cambio de moneda, retenciones o retiro. El importe autorizado todavía puede estar pendiente; la fecha de liquidación determina cuándo el negocio puede utilizar los fondos.",
"Compara proveedores con la misma venta hipotética y registra tarifa porcentual, cargo fijo, tipo de cambio, plazo de liquidación, reserva y política de contracargos. Una tasa anunciada baja puede terminar costando más si añade conversión o dificulta recuperar el dinero.",
],
4: [
"Una computadora de novecientos dólares puede utilizarse varios años; pagarla completa hoy no responde por sí solo cómo se reconoce contablemente. Separa movimiento de efectivo, activo, gasto y regla fiscal, y confirma el tratamiento local antes de presentar cifras.",
"Al cierre, concilia cada registro con banco, facturas y comprobantes. Si un saldo no coincide, busca la transacción, fecha, moneda o comisión que lo explica. Ajusta con una referencia trazable; no cambies el número para que el reporte simplemente cuadre.",
],
5: [
"Si la dueña transfiere doscientos dólares a la cuenta comercial para pagar una factura, el movimiento no proviene de un cliente. El registro debe mostrar origen, propósito y contrapartida; su clasificación final depende de la entidad y las reglas aplicables.",
"La separación facilita saber si la operación produce margen y evita mezclar gastos personales con costos del negocio. Usa cuentas y medios de pago distintos, conserva recibos y concilia transferencias en ambos lados antes de preparar el reporte mensual.",
],
6: [
"Una tienda puede confirmar el pago y entregar acceso, pero también puede duplicar un pedido o fallar al enviar el correo. Diseña esos estados antes de automatizar: quién detecta el error, cómo se corrige y cómo recibe ayuda el cliente.",
"El costo real incluye configuración, capacitación, integración, mantenimiento, tiempo de corregir fallos y posibilidad de exportar datos. Comienza con un flujo de bajo riesgo y compara la salida automática con una revisión manual antes de delegar operaciones críticas.",
],
7: [
"Doscientos cincuenta dólares por cinco diseños equivalen a cincuenta por pieza solo si alcance, dificultad y derechos son comparables. Define entregables, fechas, revisiones, aprobación y licencia por escrito; el precio total no explica qué recibe cada parte.",
"Acordar resultados no elimina obligaciones laborales o fiscales. La clasificación depende de hechos y legislación local, no solo del nombre del contrato. Si hay duda, confirma la norma con una fuente oficial o asesoría competente antes de iniciar la relación.",
],
8: [
"Si una campaña cuesta trescientos dólares y atrae quince clientes nuevos, el costo observado es veinte dólares por cliente. Para saber si funciona, compáralo con el margen neto y el tiempo de recuperación, no únicamente con el precio de venta.",
"Anota fuente, periodo y definición de cliente nuevo. Incluye devoluciones y costos variables, y compara periodos equivalentes. El promedio puede ocultar canales distintos o clientes que compran una vez y no vuelven; añade una métrica de calidad al tablero.",
],
9: [
"Pasar de veinte a ochenta pedidos semanales multiplica por cuatro la demanda. Antes de aumentar publicidad, mide cuánto tarda producción, entrega y soporte; una cola creciente indica que el sistema no está absorbiendo el volumen previsto.",
"Escala en incrementos pequeños y define límites de calidad, retrasos, caja y reembolsos. Si una señal rebasa el umbral, pausa la expansión y corrige el cuello de botella. Más pedidos solo crean valor cuando el negocio puede cumplir la promesa.",
],
10: [
"En un plan trimestral, los días uno a treinta preparan la prueba; del treinta y uno al sesenta se observa su operación; del sesenta y uno al noventa se revisan resultados y obligaciones. Cada hito necesita responsable, fecha y evidencia.",
"El presupuesto debe reservar efectivo para costos, cobros tardíos y reembolsos. Define de antemano qué resultado justifica continuar y qué deterioro exige pausar. Así la decisión final responde a datos y calidad, no a la inversión ya gastada.",
],
}

M5_STAGE_NOTES = {
1: [
"Una propuesta clara nombra cliente, problema y resultado, pero también límites: cuándo se entrega, qué soporte incluye y qué depende de terceros. Si la promesa no puede comprobarse en una compra real, el modelo de ingresos todavía descansa en una hipótesis.",
"El flujo de caja no se juzga por un solo mes. Compara fechas de cobro y pago, separa partidas excepcionales y calcula el saldo mínimo. Si la operación exige financiar déficits repetidos, revisa precio, costos y calendario antes de crecer.",
],
2: [
"Una tasa siempre necesita una base estable. Cincuenta solicitudes entre quinientas visitas no es la misma conversión que diez compras entre veinte pagos iniciados. Anota los conteos originales junto al porcentaje para que el equipo pueda detectar cambios reales.",
"Una mejora se valida con el mismo canal, audiencia y periodo, y con un volumen suficiente para interpretar variaciones. No cambies precio, página y forma de pago a la vez; si mejora la compra pero empeoran devoluciones, aún no es un resultado saludable.",
],
3: [
"El procesador puede mostrar una operación autorizada antes de que el banco reciba el dinero. Registra por separado cobro, comisión, conversión, retención y depósito; conciliar esos momentos evita inflar ventas disponibles y permite explicar cada diferencia.",
"Antes de habilitar un método, prueba el recorrido de compra y reembolso con un monto pequeño y confirma cómo se registra en la cuenta. Revisa límites por país y documentos exigidos; un proveedor disponible hoy puede cambiar condiciones después.",
],
4: [
"Una factura fechada, un pago bancario y una compra no son el mismo dato contable. Cada comprobante respalda una parte del registro; conserva fecha, proveedor, propósito y categoría. Así puedes rastrear el número del reporte hasta la operación original.",
"El cierre mensual busca explicar diferencias, no forzar coincidencias. Compara efectivo, cuentas pendientes, costos y activos; revisa transacciones sin soporte y documenta ajustes. En materia fiscal, confirma las reglas locales antes de usar una clasificación como deducción.",
],
5: [
"Registrar una transferencia no basta: identifica quién aporta, quién recibe y para qué se usa. El origen personal de los fondos debe quedar visible incluso cuando ambos saldos pertenecen a la misma persona; la forma legal define el tratamiento formal.",
"Un control simple asigna autorización, pago y conciliación a pasos revisables. Si una sola persona realiza todo, añade evidencia y revisión periódica. Eso reduce errores, pagos duplicados y dudas al preparar estados o responder preguntas de socios y autoridades.",
],
6: [
"Escribe requisitos antes de elegir software: tarea, usuarios, permisos, datos, costo y resultado esperado. Una lista corta permite comparar alternativas sin dejarse guiar por funciones vistosas que no resuelven el cuello de botella medido.",
"El piloto debe tener un límite, una alternativa manual y una manera de recuperar datos. Si el sistema falla, documenta quién toma pedidos y cómo evita duplicados. La automatización se amplía solo después de verificar precisión y atención al cliente.",
],
7: [
"El precio por pieza sirve solo si las piezas tienen esfuerzo y alcance comparables. Un cambio de alcance, más revisiones o uso comercial distinto puede requerir otro acuerdo; deja esos supuestos visibles antes de aceptar el calendario.",
"Al aprobar, vincula cada pago con una entrega verificable y conserva evidencia de aceptación. Confirma quién posee archivos y derechos de uso, y revisa confidencialidad y clasificación laboral según la ley aplicable antes de renovar.",
],
8: [
"El costo de adquisición no responde si un cliente es rentable. Calcula margen después de costos variables, reembolsos y tarifas, y compara cuánto tarda en recuperarse el gasto de captación. No mezcles clientes existentes con nuevos al dividir la campaña.",
"Un tablero útil une adquisición, conversión, margen y calidad bajo periodos definidos. Si el CAC baja porque se dejó de atender a compradores adecuados, la cifra aislada engaña. Registra fuente y decisión para saber qué cambio produjo el resultado.",
],
9: [
"Capacidad no es solo número de pedidos: considera horas de producción, tiempos de proveedores, errores, cobros y soporte posterior. El cuello aparece donde crece la espera o se deteriora la entrega; mide esa etapa antes de sumar volumen.",
"Define un límite de pedidos, retrasos, quejas o caja que obligue a pausar. Prueba un aumento pequeño, revisa calidad y reembolsos y solo entonces repite. Si el proceso no resiste el lote, ampliar publicidad multiplica el problema.",
],
10: [
"Cada hito de noventa días debe convertirse en una tarea visible, una persona responsable y una evidencia fechada. El presupuesto incluye operación y contingencia; una campaña sin reserva para devoluciones puede consumir el dinero de obligaciones prioritarias.",
"En la revisión compara lo planificado con caja, calidad y cumplimiento. Continúa solo si la evidencia respalda la hipótesis; ajusta si el problema es corregible y detente si el costo o el riesgo supera el límite acordado.",
],
}

def sentences(text: str) -> list[str]:
    protected = re.sub(r"(?<=\d)\.(?=\d)", "\x00", text)
    return [part.replace("\x00", ".").strip() for part in re.findall(r"[^.!?]+[.!?]*", protected) if part.strip()]


def board_label(text: str, limit: int = 42) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).strip().strip(" .;:—–")
    # Board labels are compact anchors, not sentences copied from the instructor.
    words = re.findall(r"[\w$%./×+−-]+", text, flags=re.UNICODE)
    if any(mark in text for mark in ("=", "→", "−", "+", "×", "/", "%")):
        # Mantén intactos los operadores: forman parte de la explicación matemática.
        if len(text) <= 58:
            return text
        return text[:55].rsplit(" ", 1)[0].rstrip(" ,.;:")
    stop = {"el","la","los","las","un","una","unos","unas","de","del","al","a","en","y","o","por","para","con","que","se","su","sus","tu","tus","es","son","como","si","no","antes","después","cuando","cada","puede","pueden","debe","deben","conviene","incluye","considera","registra","revisa","compara","identifica","confirma","anota","define","evalúa","mantén","evita","calcula","consulta","prepara","usa","aplica","separa","documenta","protege","verifica","ajusta","marca","elige","asigna","relaciona","toda","todo","cuesta","paga","recibe","recibir","genera","llegan","llega","imagine","imagina","piensa","mira","empieza","finalmente","ahora","primero","segundo","tercero","después","observado","observada","concreta","usuaria","práctico","práctica","criterio","clave","podrás","necesitas","necesario","importa","sirve","hacer","tener","ser","estar","queda","deja","parte","caso","ejemplo","existen","vienen","vender","vendido","productos","servicios","ganas","gana","gastan","gastas","gasto","pagar","pagas","pagado","entra","entran","sale","salen","salida","entradas","final","mes","porcentaje","parece","parecen","muestra","demuestra","usa","usando","lleva","llevan","cambia","cambian","anterior","mismo","misma","mismos","mismas","día","hora","trabajo","año","años","primero","luego","después"}
    selected = [word for word in words if word.lower() not in stop]
    if len(selected) < 2:
        selected = words
    label = " · ".join(selected[:3])
    if len(label) > limit:
        label = " · ".join(selected[:2])
    return label[:limit].rstrip(" ·,.;:")


def build(module_no: int, lesson_no: int, title: str, objective: str, case: str, stages: list[tuple[str,str,str]], case_board: str | None = None) -> dict:
    course_title = COURSE[module_no - 1]["lessons"][lesson_no - 1]
    spoken_title = re.sub(r"\s*\(integrador\)\s*$", "", course_title, flags=re.IGNORECASE)
    steps = []
    for index, (stage, concept, action) in enumerate(stages):
        parts = []
        if index == 0:
            parts.extend([
                f"¡Bienvenido a la clase {lesson_no} del módulo {module_no}! Hoy veremos «{spoken_title}».",
                f"Partimos de una situación concreta: {case.strip()}",
                f"Al terminar, podrás {objective[0].lower() + objective[1:]}",
            ])
        else:
            parts.append(TRANSITIONS[index])
        concept_start = len(sentences(" ".join(parts)))
        parts.append(concept.strip())
        action_text = action.rstrip(".")
        is_formula = any(symbol in action for symbol in ("=", "→", "−", "+", "×", "/", "%"))
        numeric_equation = bool(re.search(r"\d", action_text) and re.search(r"[=−+×÷/]", action_text))
        if numeric_equation and action_text not in " ".join(parts):
            parts.append(f"Al sustituir los datos, el cálculo queda así: {action_text}.")
        if module_no == 4 and lesson_no == 4 and index == 1:
            parts.append("La práctica convierte información en aprendizaje observable.")
        elif module_no == 4 and lesson_no == 6 and index == 1:
            parts.append("Incluye producción, cobro, soporte y tiempo propio.")
        elif module_no == 4 and lesson_no == 9 and index == 1:
            parts.append("Una duda repetida señala dónde las instrucciones fallan.")
        elif module_no == 4 and lesson_no == 10 and index == 1:
            parts.append("Reserva margen para cambios, devoluciones y pagos tardíos.")
        if module_no == 4 and lesson_no == 9 and index == 8:
            parts.append("Mide visitas pertinentes y tareas completadas por canal; el alcance alto sin intención de compra no valida la propuesta.")
        elif module_no == 4 and lesson_no == 10 and index == 10:
            parts.append("Si el umbral no se cumple, el plan debe decir qué pausar, cuánto proteger para reembolsos y qué aprender antes de repetir.")
        elif module_no == 5 and lesson_no == 7 and index == 11:
            parts.append("Si falta aprobar el alcance del siguiente hito, confirma condiciones y calendario antes de autorizar un nuevo pago.")
        elif module_no == 3 and lesson_no == 10 and index == 11:
            parts.append("En la semana siguiente, revisa el criterio con datos nuevos y registra qué cambió en tu decisión.")
        elif module_no == 4 and lesson_no == 4 and index == 4:
            parts.append("Conserva el mismo periodo y segmento al comparar los resultados para que la diferencia sea interpretable.")
        elif module_no == 4 and lesson_no == 10 and index == 11:
            parts.append("Comienza con una prueba pequeña y escala únicamente cuando la entrega y el soporte funcionen.")
        if module_no in (3, 4) and index in (0, 2, 4, 6, 8, 10):
            depth_index = (index + lesson_no - 1) % len(C34.DEPTH[module_no])
            parts.append(C34.DEPTH[module_no][depth_index])
        elif module_no == 5 and index in (2, 10):
            parts.append(M5_STAGE_NOTES[lesson_no][0 if index == 2 else 1])
        elif module_no == 5 and index in (4, 8):
            parts.append(M5_DEPTH[lesson_no][0 if index == 4 else 1])
        say = " ".join(parts)
        parsed = sentences(say)
        action_sentence = next((i for i, sentence in enumerate(parsed) if action_text in sentence), concept_start)
        stage_sentence = next((i for i, sentence in enumerate(parsed) if stage.lower() in sentence.lower()), 0)
        big = course_title if index == 0 else stage
        big_cue = 1 if index == 0 else stage_sentence
        if is_formula:
            label = board_label(action)
            teaching_visual = f"<div class='formula' data-at='{action_sentence}'>{html.escape(label)}</div>"
        else:
            concept_first = sentences(concept.strip())[0] if sentences(concept.strip()) else concept
            label = board_label(concept_first)
            teaching_visual = f"<div class='coins'><span data-at='{concept_start}'>{html.escape(label)}</span></div>"
        board = f"<div class='big' data-at='{big_cue}'>{html.escape(big)}</div>{teaching_visual}"
        steps.append({"title": stage, "say": say, "board": board})

    source_path = ROOT / f"m{module_no:02d}" / f"l{lesson_no:02d}.json"
    old = json.loads(source_path.read_text(encoding="utf-8"))
    return {"title": course_title, "objective": objective, "video_url": old.get("video_url", ""),
            "steps": steps, "questions": old.get("questions", [])}


def main() -> None:
    # M3–M4 tienen doce etapas específicas por clase; M5 usa una secuencia de
    # flujo operativo que se conecta con el caso particular de cada lección.
    for module_no in (3, 4):
        for lesson_no, raw in enumerate(C34.LESSONS[module_no], 1):
            title, objective, case, _takeaway = raw
            stages = C34.STEP_DATA[module_no][lesson_no - 1]
            case_board = C34.STEP_DATA[module_no][lesson_no - 1][6][2]
            data = build(module_no, lesson_no, title, objective, case, stages, case_board)
            (ROOT / f"m{module_no:02d}" / f"l{lesson_no:02d}.json").write_text(
                json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for lesson_no, lesson in enumerate(C57.LESSONS[5], 1):
        title, objective, case = lesson
        data = build(5, lesson_no, title, objective, case, M5_STAGES[lesson_no])
        (ROOT / f"m05" / f"l{lesson_no:02d}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("Rediseño didáctico generado: módulos 3–5, 30 clases.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Genera guiones, ejemplos, pizarras y evaluaciones de los módulos 5 a 7."""
from __future__ import annotations
import html, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sincronizar_pizarras import sentences, short_excerpt

ROOT=Path(__file__).resolve().parent.parent/"app"/"content"

LESSONS={
5:[
("Modelo de negocio y flujo de caja","Describir cliente, propuesta, ingresos, costos, margen y calendario de efectivo antes de concluir que una actividad es viable.","Un negocio cobra 1,000 dólares en marzo, pero paga 700 en costos durante marzo y 500 de una factura previa. El saldo y la ganancia del mes no son la misma medida."),
("El embudo de ventas","Mapear descubrimiento, interés, evaluación, compra y atención posterior; medir conversiones por etapa sin confundir actividad con ventas.","De 500 visitas pertinentes, 50 personas solicitan información, 20 inician el pago y 10 lo completan. Cada tasa describe una etapa, no una promesa futura."),
("Cobros internacionales y pasarelas de pago","Comparar disponibilidad, monedas, tarifas, liquidación, contracargos, reembolsos y requisitos de verificación de proveedores de pago.","Una venta de 100 dólares tiene 3 dólares de tarifa y un tipo de cambio que debe confirmarse antes de registrar cuánto recibe el negocio."),
("Contabilidad básica de tu negocio","Organizar comprobantes y clasificar ingresos, costos, gastos, activos, pasivos y movimientos de efectivo para producir registros útiles y comprobables.","Una computadora de 900 dólares se paga hoy y se utilizará varios años; el tratamiento contable y fiscal depende de reglas locales que deben confirmarse."),
("Separar finanzas personales y del negocio","Mantener cuentas, medios de pago y registros diferenciados; documentar aportes y retiros según la forma legal y las reglas aplicables.","La dueña transfiere 200 dólares personales a la cuenta del negocio para cubrir una factura; registra el origen y la naturaleza de la operación, no la clasifica automáticamente como venta."),
("Herramientas y automatización","Elegir herramientas por una tarea y un volumen reales, evaluar seguridad, costo total, exportación de datos, respaldo y ruta manual ante fallos.","Una tienda automatiza confirmaciones de pago, pero debe revisar pedidos duplicados y disponer de una forma de corregir un acceso que no se entregó."),
("Contratar y delegar","Definir resultados, autoridad, presupuesto, comunicación y controles al asignar trabajo; distinguir empleo y contratación conforme a la ley aplicable.","Una persona externa entrega cinco diseños por 250 dólares, con alcance, fechas, licencia de uso y aceptación acordados por escrito."),
("Métricas clave","Seleccionar métricas con fórmula, periodo y fuente claros; relacionar adquisición, conversión, margen, caja, retención y calidad de servicio.","En un mes se gastan 300 dólares para adquirir 15 clientes nuevos; el costo observado es 20 dólares por cliente antes de otros costos."),
("Escalar sin perder calidad","Aumentar capacidad gradualmente mediante procesos, documentación y controles; vigilar caja, soporte, errores, privacidad y dependencia de proveedores.","Los pedidos pasan de 20 a 80 por semana, pero las respuestas de soporte se retrasan. Antes de duplicar publicidad, el equipo mejora el proceso de atención."),
("Plan operativo (integrador)","Convertir la estrategia en un plan de 90 días con responsables, presupuesto, procesos, métricas, cumplimiento y criterios para ajustar o detener.","Un plan trimestral asigna responsable y presupuesto a una prueba de canal, reserva fondos para reembolsos y define una revisión semanal de caja y calidad.")],
6:[
("Por qué existen las estructuras legales","Explicar que una estructura organiza propiedad, autoridad, responsabilidad y obligaciones; elegirla por necesidades reales y asesoría local, no por promesas de anonimato o ahorro automático.","Dos socios quieren vender un servicio y contratar personal. Antes de elegir una entidad, aclaran quién aporta capital, quién decide y cómo se resolvería una salida."),
("Persona física y persona jurídica","Distinguir actividad realizada por una persona de una entidad reconocida por la ley; comprender que registro, responsabilidad e impuestos varían según jurisdicción.","Una consultora factura 2,000 dólares como persona física y analiza constituir una entidad. El nombre comercial por sí solo no crea necesariamente una persona jurídica."),
("Qué es una LLC","Reconocer rasgos generales de una compañía de responsabilidad limitada, su acuerdo de operación, miembros, administración y obligaciones, sin tratarla como solución universal.","Dos miembros acuerdan aportes distintos y definen votación, distribución y salida en un documento. La protección depende de la ley y del cumplimiento, no solo de llamar LLC al negocio."),
("Otras sociedades comunes","Comparar de forma general empresas individuales, sociedades, corporaciones y entidades limitadas atendiendo a gobierno, responsabilidad, inversión y cumplimiento local.","Una empresa que busca emitir acciones puede necesitar una forma distinta de un emprendimiento de dos personas que prefiere administración sencilla."),
("Elegir jurisdicción: criterios","Evaluar lugar de actividad, residencia, clientes, costos, tribunales, obligaciones, banca y sustancia; evitar elegir por publicidad o una tasa aislada.","Un fundador vive y opera en un país, pero considera registrar una entidad en otro. Compara obligaciones en ambos lugares antes de pagar una formación."),
("Obligaciones de registro y mantenimiento","Identificar registros iniciales, renovaciones, informes, licencias, impuestos, libros y cambios que deben actualizarse en cada jurisdicción relevante.","Una entidad debe presentar un informe anual y pagar una tasa local antes de una fecha específica. El calendario se confirma en el portal oficial, no en un recordatorio comercial."),
("Cuentas bancarias y cumplimiento (KYC)","Entender la identificación de clientes y beneficiarios, origen de fondos y documentación que bancos o proveedores regulados pueden solicitar.","Un banco solicita documentos de identidad, dirección y actividad económica. La persona prepara información legítima y coherente en vez de ocultar quién controla la cuenta."),
("Agente registrado, dirección y sustancia","Distinguir un agente para recibir notificaciones de una oficina operativa; evaluar presencia, actividad y obligaciones reales sin simular operaciones.","Contratar una dirección postal puede cumplir una función de notificación, pero no demuestra por sí sola que exista oficina, empleados o gestión en ese lugar."),
("Errores y mitos frecuentes","Corregir ideas de que una entidad elimina impuestos, protege actos fraudulentos, garantiza privacidad absoluta o sustituye permisos y obligaciones locales.","Un proveedor promete cero impuestos y anonimato total por una tarifa única. La empresa verifica fuentes oficiales y solicita una opinión independiente antes de contratar."),
("Cómo elegir tu estructura (integrador)","Preparar una comparación de alternativas con objetivos, propiedad, riesgos, costos, jurisdicciones, cumplimiento y preguntas para profesionales cualificados.","Una persona compara dos formas posibles usando costo inicial, mantenimiento, responsabilidad, tributación y lugar real de operación antes de decidir con asesoría local.")],
7:[
("Principios de los impuestos","Entender sujeto, hecho imponible, base, tasa, periodo, declaración y pago; identificar autoridad competente y consultar normas vigentes aplicables.","Una profesional recibe 1,000 dólares por un proyecto. El ingreso puede generar obligaciones según residencia, fuente, actividad, deducciones permitidas y calendario local."),
("Residencia fiscal","Distinguir residencia fiscal de ciudadanía, domicilio migratorio o dirección postal; revisar pruebas y reglas de cada país involucrado antes de concluir dónde se tributa.","Una persona pasa temporadas en dos países y dirige su negocio desde uno. Días, vivienda, familia, actividad y reglas locales pueden ser relevantes; el caso requiere análisis profesional."),
("Ingresos globales y sistemas territoriales","Comparar a nivel general sistemas que gravan ingresos mundiales o determinados ingresos de fuente local; confirmar alcance, excepciones y créditos en la ley vigente.","Una residente obtiene 5,000 dólares de clientes extranjeros. No se determina el impuesto por la nacionalidad del cliente solamente: importan residencia, fuente y reglas aplicables."),
("Impuestos sobre ingresos de negocio","Diferenciar ingresos brutos, costos, gastos deducibles, utilidad y pagos a cuenta; mantener evidencia y separar el cálculo contable del tratamiento fiscal legal.","Un negocio factura 10,000 dólares y documenta 4,000 de costos. La diferencia aritmética no es automáticamente la base imponible: deben revisarse clasificación y reglas."),
("IVA y ventas digitales","Reconocer que IVA, impuesto sobre ventas u otros gravámenes dependen de lugar, cliente, umbrales, registro, producto y reglas de plataforma.","Una venta digital de 50 dólares llega a un cliente en otro país. El vendedor comprueba si debe registrarse, cobrar, informar o conservar prueba de ubicación."),
("Convenios contra la doble imposición","Comprender que los convenios asignan o coordinan derechos tributarios y alivios bajo condiciones; revisar residencia, tipo de ingreso, beneficiario y procedimientos.","Una persona recibe intereses de otro país y consulta si existe convenio y qué certificado o formulario se requiere para reclamar un tratamiento previsto."),
("Reportes de sociedades y cuentas en el extranjero","Identificar que pueden existir declaraciones informativas sobre entidades, cuentas o beneficiarios además del impuesto; verificar umbrales y plazos oficiales.","Un propietario tiene una participación en entidad extranjera y una cuenta de negocio. Pregunta qué reportes aplican en cada jurisdicción y conserva saldos y documentos."),
("Evasión, elusión y planificación legal","Separar ocultamiento o falsedad de planificación permitida y sustancia económica; evitar transacciones ficticias y documentar propósito y asesoría independiente.","Un promotor ofrece emitir facturas por servicios nunca prestados. La empresa rechaza la operación, conserva evidencia y busca consejo profesional sobre correcciones."),
("Deducciones y estructura de costos","Evaluar que una deducción requiere elegibilidad, relación con actividad y respaldo según la ley local; clasificar con prudencia y no convertir gastos personales en costos comerciales.","Una laptop se usa parte del tiempo para el negocio. Se conserva factura y registro de uso, y se consulta cómo tratar proporción, depreciación y documentación."),
("Tu calendario fiscal (integrador)","Organizar fechas de registro, declaraciones, pagos, reportes y conservación de documentos; asignar responsable y margen para revisión profesional.","Un calendario anual incluye declaración trimestral, renovación de licencia y reporte informativo, cada uno verificado en el sitio oficial correspondiente.")]
}

STAGES={
5:[
("El cliente y el problema","Empieza identificando quién compra, qué tarea necesita resolver y qué alternativa usa actualmente. Una propuesta sin cliente definido dificulta estimar precio, canal, soporte y costos de adquisición.","Anota una persona usuaria concreta, la tarea y la evidencia observada antes de describir una solución."),
("Propuesta de valor","Explica qué recibe el cliente, qué resultado está dentro de tu control y qué queda fuera. Alinea el mensaje con la entrega real y evita promesas de ingresos o resultados garantizados.","Compara la promesa con el producto disponible y elimina cualquier afirmación que no puedas respaldar."),
("Ingresos y costos","Separa ingresos cobrados, ingresos pendientes, costos variables y gastos periódicos. Considera tarifas de pago, reembolsos, impuestos, soporte, herramientas y tiempo del equipo al estimar margen.","Clasifica cada cifra y registra si es cobrada, comprometida, estimada o todavía incierta."),
("Margen y punto de equilibrio","El margen de contribución aproxima cuánto queda de cada venta después de costos variables. Relaciónalo con costos fijos y volumen, sin presentar el punto de equilibrio como pronóstico de ventas.","Calcula con supuestos claros y repite la prueba si cambian precio, costo o devoluciones."),
("Ciclo de caja","La fecha de venta puede ser distinta de la fecha de liquidación y de vencimiento de facturas. Un negocio rentable en papel puede quedarse sin efectivo si cobra tarde o paga antes.","Ordena entradas y salidas por fecha y señala el saldo mínimo de caja del periodo."),
("Proceso de venta y entrega","Dibuja desde el primer contacto hasta la entrega y el soporte. Define responsable, confirmación, excepción, reembolso y cierre para evitar que una compra quede sin servicio.","Prueba el recorrido como cliente y registra dónde falta información o intervención humana."),
("Cobro y conciliación","Compara transacciones autorizadas, liquidadas, tarifas, contracargos y depósitos bancarios. Usa reportes del proveedor y la cuenta financiera; no consideres un estado de pantalla como conciliación completa.","Concilia muestra, periodo y moneda, y resuelve diferencias antes de cerrar registros."),
("Registros y controles","Conserva comprobantes, contratos, decisiones y permisos con acceso limitado y respaldo. Establece revisión para pagos inusuales, cambios de cuenta, descuentos y devoluciones.","Asigna quién inicia, quién aprueba y quién verifica una operación material."),
("Personas y capacidad","Define carga de trabajo, habilidades y cobertura antes de aumentar ventas. Delegar requiere instrucciones, autoridad y seguimiento, no solo una transferencia de tareas.","Compara demanda prevista con horas disponibles y con el tiempo de soporte real."),
("Métricas de negocio","Elige indicadores con fórmula, fuente y periodo; combina cantidad con calidad, caja y satisfacción. Una tasa de conversión aislada puede ocultar devoluciones o clientes inadecuados.","Cada tablero debe responder una decisión concreta, no solo verse activo."),
("Riesgos y continuidad","Identifica fallos de plataforma, pagos, proveedores, datos, personas y liquidez. Prioriza por impacto y probabilidad y prepara una respuesta proporcionada, incluyendo comunicación a clientes.","Documenta el primer paso, responsable y alternativa temporal para cada riesgo prioritario."),
("Revisión y decisión","Compara resultados con hipótesis, presupuesto y obligaciones. Decide continuar, ajustar o pausar con límites previamente definidos y conserva la razón para revisar más adelante.","Deja fecha de revisión y criterio de pausa por escrito.")],
6:[
("Objetivo y actividad","La forma jurídica debe responder a actividad, participantes, riesgo, inversión y continuidad deseada. Escribe estos hechos antes de escoger una etiqueta o jurisdicción.","Describe dónde se trabaja, quién decide y qué compromisos se asumirán."),
("Persona y entidad","Una entidad puede tener personalidad y obligaciones separadas bajo ciertas leyes, pero la separación exige formalidad y conducta consistente. La protección no cubre cualquier acto ni elimina responsabilidad personal en todos los casos.","Pregunta qué regla concreta crea la separación y qué actos pueden limitarla."),
("Propiedad y gobierno","Define propietarios, aportes, votos, administradores, distribución y procedimientos para desacuerdo, incapacidad o salida. Documenta acuerdos conforme a requisitos legales aplicables.","Ensaya un desacuerdo importante y comprueba si los documentos indican cómo resolverlo."),
("Responsabilidad y límites","Comprende diferencias entre responsabilidad de la entidad, garantías personales, conducta propia y obligaciones regulatorias. Una estructura no es permiso para engañar, mezclar fondos o ignorar contratos.","Enumera qué riesgo se pretende ordenar y cuál permanece incluso tras constituir."),
("Jurisdicción y conexión real","La jurisdicción afecta registro, tribunales, informes, impuestos y costos. El lugar donde se administra o realiza actividad puede crear deberes adicionales aunque la entidad se haya formado fuera.","Lista jurisdicciones conectadas con personas, oficinas, clientes y actividad antes de comparar."),
("Formación y documentos","Verifica nombre, agente, formulario, acuerdo interno, licencias y registros en fuentes oficiales. Un certificado de incorporación no reemplaza contratos internos ni permisos de operación.","Guarda versión, fecha, autoridad emisora y comprobante de cada presentación."),
("Obligaciones continuas","Registra renovación, informes, tasas, cambios de propiedad, actas y declaraciones. La frecuencia y el contenido dependen de la jurisdicción; confirma calendarios y consecuencias en portales oficiales.","Crea recordatorios con responsable y margen antes de cada vencimiento."),
("Identidad, banca y beneficiarios","Bancos y servicios regulados pueden pedir identidad, propietarios, actividad, origen de fondos y documentos corporativos. Presenta información coherente y actualiza cambios de control.","No prestes identidad, inventes dirección ni uses documentos de terceros."),
("Presencia y sustancia","Distingue domicilio para notificaciones de sede, dirección de negocio y actividad económica. No describas empleados, oficina o gestión que no existen.","Registra dónde ocurren decisiones y operaciones en realidad."),
("Costo total y alternativas","Suma creación, asesoría, renovación, contabilidad, banca y cumplimiento en cada lugar. Una entidad adicional añade deberes; compara también la alternativa de no constituir todavía.","Compara costos de varios años con una necesidad concreta."),
("Señales de riesgo","Desconfía de garantías de cero impuestos, anonimato total, protección absoluta o formación urgente. Verifica profesional, alcance, tarifa, licencia y fuentes legales sin depender del vendedor.","Pausa si una oferta evita hablar de obligaciones y límites."),
("Decisión con asesoría","Prepara preguntas y hechos para un abogado, contador u otro profesional autorizado en la jurisdicción pertinente. Pide explicar opciones, costos, conflictos y pasos posteriores antes de firmar.","Registra recomendación, supuestos, responsable de cumplimiento y próxima revisión.")],
7:[
("Sujeto y hecho imponible","Para analizar un impuesto identifica quién tributa, qué hecho produce obligación, qué autoridad interviene, en qué periodo y qué evidencia respalda la operación.","Formula la pregunta tributaria antes de buscar una tasa aislada."),
("Residencia y presencia","Residencia fiscal puede depender de pruebas y reglas nacionales; nacionalidad, visa o dirección postal no resuelven por sí solas todos los casos.","Registra fechas y conexiones relevantes y confirma los criterios oficiales aplicables."),
("Fuente y alcance","Determina cómo define cada ley la fuente del ingreso y a quién alcanza. El lugar del cliente, servidor o banco puede no ser el único factor.","No infieras el tratamiento solo por la moneda o ubicación del pagador."),
("Base, tasa y periodo","Separa monto bruto, base gravable, deducciones permitidas, tasa y periodo. Revisa reglas progresivas, umbrales y moneda con fuentes vigentes.","Conserva el cálculo paso a paso y deja explícitos sus supuestos."),
("Utilidad y gastos","Un gasto solo reduce base si cumple los requisitos legales y de documentación. Mantén uso comercial, comprobante y clasificación separados de la conveniencia económica.","No reclasifiques gastos personales para obtener una reducción."),
("Ventas y consumo","Impuestos indirectos pueden exigir registro, cobro, facturación o reporte según producto, cliente, ubicación y umbral. Las reglas de plataformas y jurisdicciones cambian.","Verifica la obligación antes de vender a una nueva región."),
("Convenios y alivio","Los convenios pueden asignar potestades o permitir alivio bajo condiciones y procedimientos; no son exención universal y suelen requerir documentación.","Confirma residencia, tipo de ingreso, elegibilidad y solicitud formal."),
("Declaraciones informativas","Una cuenta, sociedad o interés extranjero puede activar reportes separados del impuesto a pagar. Verifica quién reporta, umbrales, formato, fechas y sanciones.","Mantén inventario de cuentas, entidades, saldos y beneficiarios reales."),
("Planificación permitida","Planificación legal parte de hechos reales, propósito y reglas vigentes. Transacciones ficticias, ocultamiento o documentos falsos pueden implicar sanciones civiles o penales.","No ejecutes esquemas prometidos como secretos o sin riesgo."),
("Evidencia y archivo","Guarda facturas, contratos, estados, comprobantes, tipo de cambio y explicación de decisiones durante el plazo exigido por la ley pertinente.","Usa repositorio seguro y reglas de acceso y retención."),
("Calendario y provisión","Estima montos y fechas con prudencia, reserva liquidez y agenda declaraciones, pagos y renovaciones. Un aviso del proveedor no sustituye el calendario oficial.","Asigna responsable y doble revisión para hitos relevantes."),
("Revisión profesional","Cuando intervienen varios países, empresas, residencia incierta o grandes importes, consulta profesionales habilitados. Lleva hechos completos, preguntas y fuentes; evita decisiones basadas en una promesa comercial.","Anota qué debe confirmarse, con quién y antes de qué fecha.")]
}

REFLECT={
5:[
"Revisa si el producto resuelve una necesidad identificable y si puedes atender a quien lo compra incluso cuando el volumen crezca.",
"No atribuyas una venta a una campaña sin revisar otras fuentes, el periodo y la calidad de los clientes que llegaron.",
"Confirma moneda de cobro y recepción; una conversión puede variar entre autorización, liquidación y registro bancario.",
"Cierra el periodo con comprobantes completos y consulta qué normas contables o fiscales aplican a tu actividad.",
"Las transferencias entre cuentas no son automáticamente ingresos; registra origen, propósito y respaldo conforme a tu forma legal.",
"Revisa permisos y protección de datos antes de dar acceso a una aplicación o conectar cuentas de clientes.",
"La clasificación laboral depende de hechos y normas locales, no del nombre que se ponga en el contrato.",
"Usa métricas comparables; una definición distinta entre meses puede crear una mejora solo aparente.",
"No sacrifiques tiempo de respuesta, exactitud ni seguridad para perseguir más transacciones.",
"Cada responsable debe saber qué puede aprobar, qué debe escalar y dónde dejar constancia.",
"Prepara una alternativa si proveedor, plataforma o persona clave no está disponible.",
"Revisa el plan con datos reales y adapta gastos antes de comprometer fondos que no tienes."],
6:[
"La estructura debe servir una actividad auténtica, no crear una apariencia que contradiga dónde y cómo se trabaja.",
"Confirma el efecto con la ley pertinente; una etiqueta comercial no determina por sí sola el trato legal o fiscal.",
"Un acuerdo entre propietarios reduce ambigüedad, pero no puede invalidar normas obligatorias ni derechos de terceros.",
"Mantén contratos, cuentas y decisiones de la entidad correctamente documentados, sin asumir que eso resuelve toda responsabilidad.",
"Inscribirse fuera puede añadir registros locales; calcula el cumplimiento combinado antes de decidir.",
"Evita enviar documentos personales por canales no verificados y limita su uso a la finalidad autorizada.",
"Una obligación omitida puede afectar estado, multas o capacidad de operar; confirma el proceso oficial de corrección.",
"Las políticas contra lavado y sanciones protegen el sistema; responde honestamente a solicitudes legítimas de debida diligencia.",
"No confundas agente registrado, oficina virtual, residencia fiscal ni centro de administración.",
"La tarifa inicial rara vez representa todos los costos de mantener una estructura en regla.",
"Solicita el contrato y alcance por escrito; distingue un proveedor de formación de un asesor independiente.",
"La decisión final debe reconocer incertidumbres, responsables y fechas; esta clase es informativa, no asesoría jurídica."],
7:[
"Las definiciones y tasas pueden cambiar; anota fecha de consulta y autoridad oficial que publica la regla.",
"Días de presencia pueden ser relevantes, pero no siempre son la única prueba de residencia.",
"Registra quién prestó el servicio, dónde se realizó y dónde están las partes, sin asumir una respuesta automática.",
"Un ejemplo numérico ilustra método, no determina el importe real ni reemplaza una declaración.",
"Exige comprobante legible y una descripción verdadera del uso del gasto.",
"Comprueba alcance de producto y ubicación del comprador con la evidencia permitida y necesaria.",
"Los beneficios de convenio suelen exigir formularios, plazos y prueba; consulta el texto vigente.",
"No revelar una cuenta o control extranjero por desconocimiento no elimina una obligación de reporte.",
"Una estructura legítima necesita hechos, propósito y cumplimiento; no existe un truco seguro para borrar obligaciones.",
"Protege información fiscal con copias, acceso restringido y tiempo de conservación adecuado.",
"Reserva efectivo para obligaciones estimadas y ajusta cuando cambien ingresos o reglas.",
"Esta explicación es educativa y general; pide asesoría fiscal local para decisiones y declaraciones reales."]}

QUIZ_END={
5:[
("¿Qué diferencia principal hay entre ganancia y flujo de caja?","La ganancia sigue criterios de ingresos y costos; el flujo registra cuándo entra y sale efectivo","Son siempre idénticos","El flujo de caja solo incluye ventas futuras","La ganancia sigue criterios de ingresos y costos; el flujo registra cuándo entra y sale efectivo","El calendario del efectivo puede diferir del reconocimiento de ingresos y costos."),
("¿Qué conviene hacer antes de escalar una campaña?","Confirmar capacidad operativa, margen, caja y calidad de servicio","Aumentar presupuesto sin revisar soporte","Medir solo visitas","Confirmar capacidad operativa, margen, caja y calidad de servicio","Crecer con controles protege la experiencia y la liquidez.")],
6:[
("¿Qué determina si una estructura es adecuada?","Actividad real, participantes, riesgos, jurisdicciones y obligaciones","Una promesa de cero impuestos","Solo el costo inicial de constitución","Actividad real, participantes, riesgos, jurisdicciones y obligaciones","La forma debe corresponder a hechos y reglas de las jurisdicciones implicadas."),
("¿Qué debe verificarse antes de contratar una formación de entidad?","Alcance, precio total, fuente oficial, obligaciones y asesoría independiente cuando haga falta","Garantía de anonimato absoluto","Que el vendedor prometa protección total","Alcance, precio total, fuente oficial, obligaciones y asesoría independiente cuando haga falta","Una decisión informada incluye costos y deberes continuos, no solo el trámite inicial.")],
7:[
("¿Qué hacer si una operación cruza fronteras y el tratamiento no está claro?","Reunir hechos y consultar normas oficiales y profesionales habilitados","Elegir la tasa más baja anunciada","Omitirla hasta recibir una carta","Reunir hechos y consultar normas oficiales y profesionales habilitados","La residencia, fuente, tipo de ingreso y reportes requieren analizar reglas aplicables."),
("¿Qué caracteriza una planificación fiscal legal y prudente?","Hechos reales, documentación, propósito y cumplimiento de las reglas vigentes","Facturas por servicios inexistentes","Ocultar cuentas y propietarios","Hechos reales, documentación, propósito y cumplimiento de las reglas vigentes","La planificación no debe basarse en falsedad, ocultamiento o transacciones simuladas.")]
}

WRONG={
5:["Contar toda venta autorizada como efectivo ya liquidado","Automatizar sin revisar errores ni reembolsos"],
6:["Asumir que formar una entidad elimina toda responsabilidad e impuesto","Elegir país solo por un anuncio de privacidad"],
7:["Usar una tasa aislada sin determinar sujeto, base ni jurisdicción","Suponer que ingresos extranjeros nunca se reportan"]}


def build_lesson(module:int, lesson_number:int, lesson:tuple, course_title:str):
    title,objective,case=lesson
    steps=[]
    board_keys=[]
    for i,(stage,concept,action) in enumerate(STAGES[module]):
        key=action.rstrip(" .")
        board_keys.append(key)
        segments=[f"En esta parte vamos a trabajar {stage.lower()}.",concept,
                  f"En «{title}», conecta este paso con el objetivo de {objective.lower()} Registra qué dato falta y qué hecho de tu situación puede cambiar la respuesta.",
                  f"Una comprobación concreta es: {key}. Registra quién realizará la tarea, qué dato necesita y qué evidencia conservarás para revisarla después."]
        case_index=None
        if i==8:
            case_index=len(sentences(" ".join(segments)))
            segments.append(f"Caso de trabajo: {case}")
        action_index=len(sentences(" ".join(segments)))
        segments.append(f"Para aplicarlo, escribe {key.lower()} y compáralo con el objetivo de esta clase. Si un dato no está confirmado, identifícalo como pendiente y no lo sustituyas por una suposición favorable.")
        segments.append(REFLECT[module][i])
        segments.append("Al cerrar, registra responsable, costo, fecha y condición de pausa para poder revisar el resultado sin depender de la memoria.")
        say=" ".join(segments)
        parts=sentences(say)
        cues=[(0,title),(action_index,short_excerpt(key))]
        if case_index is not None:
            cues.append((case_index,short_excerpt(parts[case_index])))
        cues.sort(key=lambda cue:cue[0])
        board=f"<div class='big' data-at='0'>{html.escape(stage)}</div><div class='coins'>"+"".join(f"<span data-at='{at}'>{html.escape(label)}</span>" for at,label in cues[1:])+"</div>"
        steps.append({"title":stage,"say":say,"board":board})
    questions=[]
    for i,((stage,concept,action),key) in enumerate(zip(STAGES[module],board_keys),1):
        options=WRONG[module].copy();options.insert((i-1)%3,key)
        questions.append({"id":str(i),"q":f"Al trabajar «{stage}», ¿qué práctica es más prudente?","options":options,"answer":key,
                          "explanation":f"{key} Esta práctica apoya el objetivo «{title}» y permite revisar decisiones con hechos y documentación."})
    for j,row in enumerate(QUIZ_END[module],13):
        q,a,b,c,answer,explanation=row
        questions.append({"id":str(j),"q":q,"options":[a,b,c],"answer":answer,"explanation":explanation})
    return {"title":title,"objective":objective,"video_url":"","steps":steps,"questions":questions}


def main():
    modules=json.loads((ROOT/"curso.json").read_text(encoding="utf-8"))["modules"]
    for module in (5,6,7):
        course=modules[module-1]
        if len(LESSONS[module])!=10 or len(STAGES[module])!=12:
            raise ValueError(f"M{module}: se requieren diez lecciones y doce etapas")
        if [x[0] for x in LESSONS[module]]!=course["lessons"]:
            raise ValueError(f"Los títulos de M{module} no coinciden con curso.json")
        folder=ROOT/f"m{module:02d}";folder.mkdir(parents=True,exist_ok=True)
        for number,lesson in enumerate(LESSONS[module],1):
            data=build_lesson(module,number,lesson,course["title"])
            path=folder/f"l{number:02d}.json"
            path.write_text(json.dumps(data,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
            words=sum(len(s["say"].split()) for s in data["steps"])
            print(f"M{module} L{number:02}: {words} palabras | {len(data['steps'])} pasos | {len(data['questions'])} preguntas")

if __name__=="__main__":main()

#!/usr/bin/env python3
"""Genera guiones, pizarras y evaluaciones para los módulos 8, 9 y 10."""
from __future__ import annotations
import html, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sincronizar_pizarras import sentences, short_excerpt

ROOT=Path(__file__).resolve().parent.parent/"app"/"content"

LESSONS={
8:[
("Qué es una holding","Explicar una sociedad matriz como propietaria de participaciones u otros activos y evaluar su propósito, costos, gobierno y obligaciones reales.","Dos empresas operativas comparten tres propietarios. Una sociedad matriz podría facilitar una gobernanza común, pero agrega registro y mantenimiento que deben compararse con el beneficio concreto."),
("Separar riesgos entre sociedades","Comprender cómo entidades separadas pueden delimitar operaciones y activos bajo ciertas leyes, y por qué separación documental, financiera y operativa importa.","Una empresa de consultoría y otra que fabrica equipos tienen riesgos distintos. El equipo compara contratos, seguros, cuentas y administración antes de proponer separar las operaciones."),
("Holding y sociedades operativas","Asignar funciones claras a una matriz y a filiales, controlar propiedad, autoridad, contratos, cuentas y responsabilidad sin crear entidades sin propósito.","Una matriz posee una filial de servicios y otra de propiedad intelectual. Cada una mantiene su actividad, registros, contratos y cuentas de acuerdo con sus funciones reales."),
("Flujo de dividendos y regalías","Distinguir dividendos, regalías, intereses y pagos por servicios; documentar condiciones, aprobaciones, retenciones y tratamiento conforme a ley y convenios aplicables.","Una filial propone distribuir 10,000 dólares de utilidad disponible a su matriz. Antes comprueba solvencia, aprobación, restricciones, retenciones y registro de la operación."),
("Propiedad intelectual dentro de la estructura","Identificar titularidad, creación, cesión, licencias, mantenimiento y valoración de propiedad intelectual; alinear contratos y actividad con derechos y obligaciones reales.","Una compañía paga 4,000 dólares por desarrollar una marca y un programa. Los contratos deben aclarar quién es titular y qué licencia usa cada entidad."),
("Sustancia económica y propósito de negocio","Relacionar cada entidad con funciones, decisiones, personas, activos, riesgos y un propósito comercial comprobable; no simular presencia o actividad.","Una matriz no tiene empleados y todas las decisiones se toman en la filial. El grupo registra los hechos y verifica qué obligaciones se desprenden de esa realidad."),
("Gobierno corporativo y documentación","Establecer autoridad, reuniones, aprobaciones, conflictos, registros y supervisión de filiales con actas y acuerdos coherentes con las decisiones efectivamente tomadas.","El directorio aprueba una inversión de 20,000 dólares después de revisar presupuesto, riesgo y conflicto declarado. Conserva acta, documentos y seguimiento."),
("Costos y cuándo no conviene una holding","Comparar costo inicial y anual, contabilidad, impuestos, banca, asesoría y tiempo con un beneficio identificable; reconocer cuándo una estructura simple es suficiente.","Un negocio pequeño con una actividad y un propietario proyecta gastos anuales de mantenimiento superiores al beneficio previsto de crear una segunda entidad."),
("Abuso de estructuras y precios de transferencia","Identificar transacciones entre vinculadas, precios que requieren soporte, riesgos de artificio y señales de abuso; mantener propósito, comparables y documentación apropiada.","Una filial paga 30,000 dólares de regalías a su matriz. El grupo documenta derechos, funciones, método de precio y normas locales antes de reportar."),
("Diseña tu esquema (integrador)","Representar propietarios, entidades, actividad, activos, flujos, jurisdicciones, riesgos, costos y cumplimiento; validar el diseño con profesionales competentes antes de implementarlo.","Un grupo con dos socios, una entidad de servicios y una marca dibuja sus relaciones, responsables y pagos, y solicita revisión legal y fiscal antes de constituir otra entidad.")],
9:[
("Conectar estructura internacional y operación local","Mapear entidades, personas, clientes, activos, contratos y actividades entre países; reconocer que registrar fuera no elimina deberes en el lugar real de operación.","Una empresa internacional vende servicios y emplea a tres personas en el país donde trabaja su fundador. Antes de crecer, identifica registros, impuestos y permisos locales."),
("Establecimiento permanente","Entender de forma general que presencia, agentes, instalaciones y actividades pueden generar obligaciones tributarias locales según la ley y el convenio pertinente.","Una persona negocia contratos de forma habitual desde una oficina local para una empresa extranjera. El grupo consulta los hechos y normas aplicables antes de asumir que no existe presencia fiscal."),
("Contratos entre empresas del grupo","Documentar servicios, préstamo, licencia, distribución y responsabilidades entre vinculadas con alcance, aprobación, precio, evidencia y cumplimiento de cada jurisdicción.","La matriz presta soporte técnico por 12,000 dólares al año. Ambas entidades registran tareas, costos, aprobación y método de facturación."),
("Repatriar utilidades legalmente","Comparar vías permitidas para transferir fondos, como dividendos, pagos documentados o devolución de préstamos; considerar solvencia, retenciones, controles y reportes.","Una filial genera 20,000 dólares disponibles. Antes de remitirlos, revisa utilidades distribuibles, reservas, aprobaciones, retención y documentación bancaria."),
("Facturación y contabilidad entre países","Alinear facturas, moneda, tipo de cambio, impuestos indirectos, cuentas intercompañía, conciliación y documentos soporte con las reglas locales.","Una empresa factura 8,000 dólares de servicios a una vinculada y registra la conversión a moneda local con fecha, fuente y política consistente."),
("Cumplimiento local y licencias","Identificar registros comerciales, permisos profesionales, protección de datos, consumo, empleo, impuestos y renovaciones según actividad y localidad.","Una plataforma extranjera empieza a vender en una ciudad nueva; revisa licencias, reglas de comercio digital y obligaciones antes de aceptar pedidos."),
("Banca y pagos entre jurisdicciones","Preparar beneficiarios, propósito, contratos y origen de fondos para bancos y proveedores regulados; considerar moneda, liquidación, sanciones y controles.","Un banco pide explicar una transferencia de 15,000 dólares entre filiales. El equipo presenta contratos, facturas y aprobaciones reales, no descripciones genéricas."),
("Contratar personal y contratistas","Evaluar lugar de trabajo, supervisión, independencia, nómina, seguridad social, retenciones, propiedad intelectual y protección laboral según normas locales.","Un desarrollador trabaja de forma continua con horario, herramientas y supervisión del grupo. Antes de llamarlo contratista, la empresa consulta los criterios de clasificación aplicables."),
("Auditorías y revisiones","Organizar evidencia y responsables para inspecciones fiscales, bancarias, laborales o societarias; responder con precisión, proteger datos y corregir errores según procedimiento.","Una autoridad solicita contratos, facturas y nómina de un periodo. La empresa conserva versiones, responde por canal oficial y documenta qué entregó."),
("Plan de implementación (integrador)","Priorizar registros, contratos, personas, banca, contabilidad y fechas para conectar la entidad internacional con la operación local de manera ordenada y revisable.","Un plan de 90 días asigna asesor local, presupuesto, responsable de licencias, revisión de contratos y fecha para comprobar el primer ciclo de facturación.")],
10:[
("Qué es patrimonio y cómo se mide","Inventariar activos, pasivos, ingresos, titularidad y liquidez para estimar patrimonio neto sin confundir valor aproximado, precio de venta y efectivo disponible.","Una familia estima una vivienda en 180,000 dólares, una deuda de 70,000 y ahorros de 25,000. El patrimonio neto ilustrativo no equivale a dinero líquido."),
("Propiedad directa e indirecta","Distinguir titularidad legal, control, beneficiario económico y derechos a través de sociedades o acuerdos; conservar un mapa actualizado y verificable.","Ana posee 60 por ciento de una matriz que posee 80 por ciento de una filial. La cadena debe mostrar propiedad, control y registros pertinentes."),
("Fideicomisos y fundaciones: usos legítimos","Describir de forma general estructuras fiduciarias o fundacionales según la ley local, posibles fines legítimos, deberes fiduciarios, costos y límites; no son soluciones universales.","Una familia considera un fideicomiso para administrar bienes destinados a educación. Revisa ley aplicable, fiduciario, beneficiarios, condiciones, reportes y asesoría independiente."),
("Beneficiario final y transparencia","Identificar a las personas naturales que poseen o controlan una entidad según definiciones legales; preparar información veraz para registros y entidades obligadas.","Una sociedad pertenece a otra sociedad y esta a dos personas. El equipo reconstruye la cadena y verifica umbrales y reglas de reporte oficiales."),
("Seguros y protección de patrimonio","Evaluar riesgos asegurables, límites, exclusiones, beneficiarios, costo, solvencia del proveedor y coordinación con otras medidas; una póliza no elimina todos los riesgos.","Una póliza cubre daños hasta 100,000 dólares pero excluye ciertos eventos. La familia compara cobertura, deducible, obligaciones de aviso y exposición residual."),
("Testamento y sucesión","Comprender el propósito de un testamento, designaciones, inventario y formalidades; confirmar reglas locales de validez, herencia forzosa, impuestos y jurisdicción.","Una persona posee activos en dos países y quiere nombrar albacea. Antes de firmar, consulta formalidades y efectos locales de cada activo."),
("Planificación para herederos","Preparar información y conversaciones graduales sobre responsabilidades, liquidez, educación y documentos sin presumir que todos los herederos desean gestionar los mismos activos.","Dos herederos recibirán participaciones de una empresa familiar. La familia explica opciones, mecanismos de salida y necesidades de liquidez antes de transferir control."),
("Gobernanza familiar","Definir cómo conversar, tomar decisiones, resolver conflictos y revisar objetivos entre generaciones, respetando privacidad, derechos y obligaciones legales.","Una familia establece una reunión anual y un protocolo para decisiones empresariales; distingue acuerdos familiares de documentos corporativos legalmente exigibles."),
("Cumplimiento y reporte patrimonial","Identificar obligaciones de declaración, beneficiario final, sucesión, cuentas y activos según residencia, ciudadanía cuando corresponda y jurisdicción; verificar fechas y umbrales.","Una persona posee una cuenta y una participación extranjera. Reúne saldos y documentos y consulta qué formularios o reportes corresponden realmente."),
("Tu plan patrimonial (integrador)","Crear un inventario seguro y un plan de revisión de propiedad, riesgos, sucesión, beneficiarios, responsables y cumplimiento con ayuda profesional cuando sea necesario.","Una familia prepara un mapa de activos, deudas y contactos, asigna responsable para actualizarlo y lleva preguntas a profesionales locales antes de cambiar titularidad.")]
}

STAGES={
8:[
("Propósito y problema","Una holding es una entidad que puede poseer participaciones o activos; su utilidad depende de objetivos concretos como gobierno, inversión o continuidad, no de una promesa genérica de ahorro.","Escribe qué problema resolvería la matriz y compara con mantener la estructura actual."),
("Mapa de propiedad","Dibuja personas, entidades, porcentajes, derechos de voto y beneficiarios. Distingue propiedad legal, control efectivo y derechos económicos que pueden ser distintos.","Verifica cada nivel con documentos vigentes y registra fuente y fecha."),
("Funciones por entidad","Define quién opera, contrata, posee activos, emplea personas y toma decisiones. Una entidad necesita función coherente, controles y registros propios.","Asigna responsables y actividades reales; evita duplicar entidades sin tarea."),
("Riesgos separados","La separación puede ayudar a delimitar riesgos bajo ciertas leyes, pero requiere respetar formalidades y no elimina garantías personales, fraude ni obligaciones propias.","Identifica qué riesgo se limita y qué riesgo permanece."),
("Activos y titularidad","Comprueba quién posee marca, software, inmuebles, efectivo y contratos. El cambio de titular puede exigir consentimiento, valoración, impuestos o registro.","No transfieras un activo hasta revisar títulos, restricciones y costos."),
("Pagos y distribución","Dividendos, intereses, regalías y servicios tienen fundamentos distintos. Registra aprobación, contrato, solvencia, retenciones y tratamiento local antes de transferir fondos.","Relaciona cada pago con derecho, servicio o decisión documentada."),
("Licencias y valor","Una licencia de propiedad intelectual define derechos, alcance, duración, territorio y contraprestación. Debe corresponder con uso y valor respaldables.","Documenta creación, titular, usuarios autorizados y método para fijar la tarifa."),
("Personas y sustancia","Compara funciones y decisiones que realmente ocurren con lo que dicen documentos y registros. No inventes empleados, oficinas o gestión.","Anota dónde se realiza cada actividad y quién tiene autoridad efectiva."),
("Gobierno y decisiones","Define quién aprueba inversiones, transferencias, conflictos y operaciones vinculadas; conserva actas y revisa que la decisión haya sido tomada por quien corresponde.","Usa una matriz de autoridad con límites y evidencia de aprobación."),
("Transacciones vinculadas","Pagos entre partes relacionadas pueden requerir precio y documentación consistentes con funciones, activos y riesgos. Las reglas dependen de jurisdicción y umbrales.","Marca las operaciones vinculadas y consulta requisitos de reporte y valoración."),
("Costo y alternativa","Suma constitución, contabilidad, declaraciones, banca, asesoría y tiempo para cada entidad. Si no hay beneficio suficiente, una estructura simple puede ser más adecuada.","Compara el costo anual con un propósito medible y alternativa."),
("Diseño y revisión","Antes de formar entidades, prepara diagrama, funciones, flujos, jurisdicciones, responsables y preguntas abiertas para revisión independiente legal, fiscal y financiera.","Asigna asesor, fecha y criterio de no avanzar si falta evidencia.")],
9:[
("Mapa internacional-local","Representa dónde están dueños, dirección, personal, clientes, activos, proveedores y decisiones. Un registro extranjero no desplaza automáticamente las conexiones locales.","Marca cada lugar de actividad y la evidencia que demuestra qué ocurre allí."),
("Presencia y establecimiento","Una oficina, agente, personal o actividad sostenida podría crear obligaciones locales según leyes y convenios; el análisis depende de hechos y excepciones.","Registra duración, facultades, contratos y lugar de trabajo antes de concluir."),
("Relación entre vinculadas","Contratos entre matriz y filial deben describir servicio, licencia, financiación o suministro real, con alcance, fecha, responsables y mecanismo de aceptación.","Compara contrato con facturas, tareas y capacidad de quien presta."),
("Precio y soporte","Determina método apropiado de precios de transferencia según reglas aplicables y conserva funciones, comparables y cálculo. No elijas una tarifa solo para mover utilidad.","Documenta hipótesis, fuente de datos, aprobación y revisión periódica."),
("Flujos de fondos","Dividendos, pagos y préstamos tienen requisitos distintos. Revisa distribución permitida, solvencia, retenciones, controles cambiarios y reportes antes de remitir.","Confirma monto disponible, ruta bancaria y papeles requeridos."),
("Factura y moneda","Emite factura con partes, servicio, fechas, impuestos y moneda correctos; registra conversión y concilia saldos intercompañía en periodos acordados.","Conserva tasa y fuente usada para cada conversión material."),
("Permisos locales","La actividad puede requerir registro, licencia, protección al consumidor, privacidad o autorización profesional. Verifica cada obligación en fuente pública vigente.","Relaciona producto y actividad con autoridad, permiso y fecha."),
("Banca y cumplimiento","El banco puede verificar beneficiarios, propósito y origen de fondos. Mantén consistencia documental y usa canales oficiales; nunca ocultes partes o falsifiques contratos.","Prepara expediente claro y actualiza cambios de control."),
("Personas y clasificación","Evalúa lugar de trabajo, control, horario, herramientas y dependencia para determinar empleo o contratación según ley local. Considera nómina, seguridad social y protección laboral.","Pide revisión antes de iniciar una relación transfronteriza estable."),
("Inspección y auditoría","Designa responsable, conserva registros íntegros y responde con precisión dentro del plazo oficial. Si detectas error, averigua el procedimiento de corrección.","Registra solicitudes, evidencia entregada, fecha y comunicaciones."),
("Continuidad operativa","Planifica fallos de proveedor, restricciones de pagos, cambio regulatorio, ausencia de personal y pérdida de acceso a documentos.","Define contacto, respaldo, proceso alternativo y comunicación a clientes."),
("Secuencia de implementación","Prioriza análisis, asesoría, registros, contratos, permisos, banca, facturación y revisión. No ejecutes transferencias complejas antes de entender sus consecuencias.","Asigna responsable, hito, presupuesto y condición para pausar cada etapa.")],
10:[
("Inventario de activos y deudas","Incluye activos, pasivos, titulares, ubicación, valor aproximado, liquidez y fecha de actualización. Evita compartir claves o información sensible en documentos no seguros.","Marca qué cifra es estimación y cuál tiene respaldo reciente."),
("Titularidad y control","Una persona puede controlar activos directamente o mediante entidades; anota cadena, porcentajes, derechos y documentos sin confundir titular con beneficiario.","Reconcilia el mapa con registros, contratos y estados disponibles."),
("Herramientas fiduciarias","Fideicomisos y fundaciones varían ampliamente por ley; pueden tener objetivos legítimos, pero exigen fiduciarios, costos, reportes y cumplimiento.","Evalúa propósito, facultades, beneficiarios, jurisdicción y alternativa más sencilla."),
("Beneficiario final","Identifica personas naturales con propiedad o control conforme a la definición legal aplicable y prepara información verdadera para autoridades y proveedores obligados.","No uses capas de sociedades para ocultar a quien controla realmente."),
("Protección ante riesgos","Combina prevención, reservas, contratos y seguros adecuados. Ninguna póliza cubre todo y ninguna transferencia elimina obligaciones existentes o derechos de acreedores.","Relaciona cada riesgo con límite, exclusión y medida preventiva."),
("Voluntad y sucesión","Prepara instrucciones y revisa formalidades, testigos, capacidad, activos extranjeros y posibles derechos familiares bajo la ley relevante.","Confirma que documentos estén firmados, localizables y actualizados."),
("Herederos y continuidad","La transferencia de riqueza implica información y preparación; comunica responsabilidades, opciones y necesidades de efectivo sin imponer roles no acordados.","Define quién aprende cada función y cómo puede pedir ayuda."),
("Reglas familiares","Acuerda principios de comunicación, conflicto, información y participación. Separa protocolo familiar, testamento, acuerdos de socios y documentos jurídicamente vinculantes.","Indica qué documento expresa cada decisión y quién lo revisa."),
("Impuestos y reportes","Residencia y ubicación de activos pueden activar declaraciones, impuestos sucesorios o reportes. Confirma reglas locales, fechas, umbrales y documentación profesional.","No concluyas que un activo está exento por estar en otra jurisdicción."),
("Privacidad y transparencia","Protege datos frente a acceso indebido y cumple reportes de propiedad, sucesión y cuentas. Privacidad no significa ocultar información legalmente exigible.","Limita acceso interno y entrega datos oficiales por canales verificados."),
("Revisión periódica","Actualiza el plan tras nacimiento, matrimonio, separación, cambio de residencia, negocio, deuda o ley; conserva fecha y motivo de cada versión.","Programa revisión y responsable en vez de depender de un evento imprevisto."),
("Plan coordinado","Integra propiedad, riesgos, seguros, documentos, sucesión, obligaciones y responsables; pide revisión coordinada de profesionales según los países y activos involucrados.","Resume decisiones, asuntos abiertos y próxima acción verificable.")]
}

REFLECT={
8:[
"No formes una entidad solo porque otra persona la recomienda; demuestra qué necesidad satisface y cómo se medirá el beneficio.",
"Actualiza el mapa cuando cambien acciones, control, beneficiarios o acuerdos, y comprueba los requisitos de reporte.",
"Los contratos y libros deben describir operaciones reales, no una historia creada después para justificar pagos.",
"La responsabilidad limitada tiene excepciones y depende de conducta y ley; confirma garantías y obligaciones personales.",
"Antes de mover titularidad consulta consentimiento, impuestos, valoración y derechos existentes.",
"No llames dividendo, regalía o servicio a un pago sin base contractual y aprobación correcta.",
"Valora propiedad intelectual con evidencia y consulta requisitos de precios entre vinculadas.",
"No declares actividad sustancial en una jurisdicción si las decisiones y operaciones ocurren en otra.",
"Documenta conflictos y abstenciones; una aprobación formal no corrige un interés no revelado.",
"Investiga umbrales y reglas actuales con fuentes de la autoridad y un profesional independiente.",
"Una matriz añade costos y obligaciones incluso cuando no genera ingresos.",
"El diseño es educativo; no sustituye opinión jurídica, fiscal, bancaria o contable local."],
9:[
"La ubicación real de las personas y operaciones puede importar más que la dirección del certificado de registro.",
"No hay una sola prueba universal de establecimiento permanente; consulta ley interna y convenio aplicable.",
"Si el servicio no se prestó como dice el contrato, corrige el registro y busca orientación sobre la forma de hacerlo.",
"La política de precios entre vinculadas requiere análisis y evidencia; no uses cifras copiadas sin comparabilidad.",
"Una transferencia internacional puede requerir aprobación, reporte y soportes adicionales; confirma antes de ejecutarla.",
"Establece una política común de moneda y conciliación para evitar diferencias difíciles de explicar.",
"Las licencias cambian por sector y localidad; verifica que la actividad concreta esté autorizada.",
"No dividas ni describas transferencias para evadir controles; explica el propósito con información veraz.",
"La etiqueta contratista no determina por sí misma la clasificación legal de una relación laboral.",
"Cumple plazos oficiales y conserva el expediente completo, no solo el documento final.",
"Prepara continuidad sin comprometer datos o fondos de clientes a un proveedor no verificado.",
"Pide revisión profesional coordinada si una operación afecta varios países o entidades."],
10:[
"El valor neto es una fotografía, no una valoración garantizada ni una recomendación de venta.",
"Una cadena clara permite saber quién decide, quién recibe beneficios y qué debe reportarse.",
"Un fideicomiso o fundación puede no ser reconocido igual en todas partes; consulta antes de transferir.",
"Reporta según definiciones vigentes aunque el titular registral sea otra entidad.",
"Revisa exclusiones, deducibles, beneficiarios y solvencia; no supongas que seguro equivale a protección completa.",
"Las formalidades testamentarias varían; documentos antiguos o mal firmados pueden no expresar una voluntad válida.",
"Prepara a herederos con información segura y conversaciones apropiadas a su edad y situación.",
"Un protocolo familiar puede orientar, pero no sustituye contratos o documentos legales requeridos.",
"Las reglas de sucesión y reporte dependen de residencia, ubicación, tipo de activo y jurisdicción.",
"No envíes inventarios patrimoniales o identificaciones por un enlace no verificado.",
"Actualiza tras cambios importantes y guarda versiones anteriores con acceso restringido.",
"La planificación patrimonial requiere asesoría local coordinada; esta lección es informativa, no asesoría legal o fiscal."]}

QUIZ_END={
8:[
("¿Qué justifica mantener una sociedad holding?","Un propósito real, gobierno claro y beneficio que compense sus costos y obligaciones","La promesa de que nunca habrá impuestos","El deseo de ocultar al propietario","Un propósito real, gobierno claro y beneficio que compense sus costos y obligaciones","La estructura debe tener una función documentada y cumplir reglas aplicables."),
("¿Cómo se documenta prudentemente un pago entre vinculadas?","Con contrato, función real, aprobación, cálculo y registros conforme a reglas aplicables","Con una factura sin servicio ni soporte","Con un precio elegido solo para mover utilidades","Con contrato, función real, aprobación, cálculo y registros conforme a reglas aplicables","Las transacciones deben reflejar hechos y conservar justificación y evidencia.")],
9:[
("¿Qué hacer antes de concluir que una entidad extranjera no tiene obligaciones locales?","Revisar actividad, personas, contratos y reglas de cada jurisdicción relevante","Confiar solo en la dirección del registro","Evitar documentar las operaciones locales","Revisar actividad, personas, contratos y reglas de cada jurisdicción relevante","La presencia y obligaciones dependen de hechos y normas, no solo del lugar de constitución."),
("¿Qué práctica apoya un flujo transfronterizo legítimo?","Contrato, propósito, autorización, registros y cumplimiento de requisitos bancarios y legales","Fraccionar pagos para evitar revisión","Usar datos de beneficiarios incompletos","Contrato, propósito, autorización, registros y cumplimiento de requisitos bancarios y legales","La documentación veraz facilita cumplimiento y revisión posterior.")],
10:[
("¿Qué debe incluir un plan patrimonial útil?","Inventario actualizado, titularidad, riesgos, documentos, responsables y revisión profesional","Solo una estimación de valor sin documentos","Una estructura secreta que evita reportes","Inventario actualizado, titularidad, riesgos, documentos, responsables y revisión profesional","El plan coordina activos y obligaciones y se actualiza cuando cambian los hechos."),
("¿Cuál es una distinción importante sobre privacidad patrimonial?","Proteger datos de forma segura y cumplir los reportes legalmente exigidos","Ocultar siempre al beneficiario final","Compartir claves para facilitar la sucesión","Proteger datos de forma segura y cumplir los reportes legalmente exigidos","La seguridad de la información debe coexistir con transparencia y cumplimiento obligatorios.")]
}

WRONG={
8:["Crear entidades sin función real para ocultar propiedad","Suponer que separar nombres elimina toda responsabilidad"],
9:["Asumir que registrar fuera elimina deberes del país de operación","Mover fondos sin contrato, soporte ni autorización"],
10:["Confundir privacidad con ocultar información exigible","Tratar valores estimados como efectivo disponible"]}


def build_lesson(module:int, title:str, objective:str, case:str):
    steps=[];board_keys=[]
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
        say=" ".join(segments);parts=sentences(say)
        cues=[(0,stage),(action_index,short_excerpt(key))]
        if case_index is not None:
            cues.append((case_index,short_excerpt(parts[case_index])))
        cues.sort(key=lambda cue:cue[0])
        board=f"<div class='big' data-at='0'>{html.escape(stage)}</div><div class='coins'>"+"".join(f"<span data-at='{at}'>{html.escape(label)}</span>" for at,label in cues[1:])+"</div>"
        steps.append({"title":stage,"say":say,"board":board})
    questions=[]
    for i,((stage,_,_),key) in enumerate(zip(STAGES[module],board_keys),1):
        options=WRONG[module].copy();options.insert((i-1)%3,key)
        questions.append({"id":str(i),"q":f"Al trabajar «{stage}», ¿qué práctica es más prudente?","options":options,"answer":key,
                          "explanation":f"{key} Esta práctica apoya el objetivo «{title}» y permite revisar decisiones con hechos y documentación."})
    for j,row in enumerate(QUIZ_END[module],13):
        q,a,b,c,answer,explanation=row
        questions.append({"id":str(j),"q":q,"options":[a,b,c],"answer":answer,"explanation":explanation})
    return {"title":title,"objective":objective,"video_url":"","steps":steps,"questions":questions}


def main():
    modules=json.loads((ROOT/"curso.json").read_text(encoding="utf-8"))["modules"]
    for module in (8,9,10):
        course=modules[module-1]
        if len(LESSONS[module])!=10 or len(STAGES[module])!=12:
            raise ValueError(f"M{module}: se requieren diez lecciones y doce etapas")
        if [x[0] for x in LESSONS[module]]!=course["lessons"]:
            raise ValueError(f"Los títulos de M{module} no coinciden con curso.json")
        folder=ROOT/f"m{module:02d}";folder.mkdir(parents=True,exist_ok=True)
        for number,(title,objective,case) in enumerate(LESSONS[module],1):
            data=build_lesson(module,title,objective,case)
            path=folder/f"l{number:02d}.json"
            path.write_text(json.dumps(data,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
            words=sum(len(s["say"].split()) for s in data["steps"])
            print(f"M{module} L{number:02}: {words} palabras | {len(data['steps'])} pasos | {len(data['questions'])} preguntas")

if __name__=="__main__":main()

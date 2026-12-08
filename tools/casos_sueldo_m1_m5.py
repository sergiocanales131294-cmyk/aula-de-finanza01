#!/usr/bin/env python3
"""Reemplaza los casos de M1–M5 por ejercicios aplicados al sueldo neto.

Cifras ilustrativas en córdobas (C$); no son cotizaciones, promesas ni asesoría
personal. Cada visual lleva data-at para aparecer junto a la frase que lo explica.
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "app" / "content"

# Cada narración sigue el caso desde el ingreso hasta una decisión observable.
# (título de etapa, frases orales, fórmula en cue 1, decisiones en cue 2, cierre cue 3)
CASES = {
(1,1): ("Del sueldo al saldo", [
"Marta recibe C$18,000 netos al mes; ese es el dinero que realmente puede planificar.",
"Entre vivienda, comida, transporte, servicios, deuda y gastos personales paga C$14,500, de modo que el flujo del mes es C$3,500.",
"Aparta C$1,000 para completar su fondo de emergencia, C$1,000 para una meta y deja C$1,500 sin comprometer mientras revisa el próximo vencimiento.",
"El saldo disponible no es todo el salario: primero se descuentan las obligaciones y los apartados con propósito."],
"C$18,000 − C$14,500 = C$3,500", ["C$1,000 · emergencia", "C$1,000 · meta", "C$1,500 · margen libre"], "Salario neto − gastos reales = flujo disponible"),
(1,2): ("Cierre mensual de Andrés", [
"Andrés recibe C$18,000 netos y C$2,000 por un trabajo puntual; ese ingreso adicional no está garantizado para el siguiente mes.",
"Sus pagos habituales suman C$17,000, por lo que el flujo antes de apartados es C$3,000.",
"Una factura anual de C$1,200 requiere reservar C$100 al mes; si además ahorra C$1,000, quedan C$1,900 para otras decisiones.",
"La reserva mensual prepara el pago futuro, pero no debe confundirse con una salida que ya ocurrió este mes."],
"C$18,000 + C$2,000 − C$17,000 = C$3,000", ["Factura anual C$1,200 ÷ 12 = C$100/mes", "Ahorro C$1,000", "Disponible después de apartados C$1,900"], "Ingreso extra puntual ≠ salario permanente"),
(1,3): ("Porcentajes sobre el neto", [
"Tomemos un sueldo neto ilustrativo de C$18,000; el porcentaje se aplica al dinero recibido, no al salario bruto.",
"La regla cincuenta, treinta y veinte asignaría C$9,000 a necesidades, C$5,400 a deseos y C$3,600 a ahorro y deuda.",
"Si las necesidades reales de esta estudiante son C$11,800, ya superan la referencia en C$2,800; forzar el porcentaje dejaría un plan imposible.",
"Primero protege vivienda, comida, salud y pagos mínimos; después ajusta metas y gastos flexibles con cifras reales."],
"C$18,000 × 20% = C$3,600", ["Necesidades guía C$9,000", "Deseos guía C$5,400", "Ahorro/deuda guía C$3,600"], "Necesidades reales C$11,800: adapta la regla"),
(1,4): ("Elegir cómo pagar la deuda", [
"Luis recibe C$18,000 netos y, después de necesidades y pagos mínimos, puede dirigir C$1,500 extra a sus deudas.",
"Tiene una tarjeta de C$6,000 al veinticuatro por ciento anual y un préstamo de C$10,000 al doce por ciento.",
"Si mantiene los mínimos en ambas y aplica el extra a la tarjeta, la estrategia avalancha prioriza la tasa mayor; la bola de nieve priorizaría el saldo menor.",
"Compara intereses, penalidades y motivación, y confirma las condiciones del contrato antes de adelantar pagos."],
"C$6,000 · 24%  |  C$10,000 · 12%", ["Mínimos en ambas", "Extra mensual C$1,500", "Avalancha · tasa mayor primero"], "No sacrifiques renta ni fondo básico para acelerar deuda"),
(1,5): ("Crédito que cabe en el sueldo", [
"Ana cobra C$18,000 netos y usa una tarjeta para una compra necesaria de C$3,000 que ya incluyó en su presupuesto.",
"Antes de aceptar, confirma fecha de corte, fecha límite, tasa, comisiones y si podrá liquidar el estado de cuenta completo.",
"Si paga el total a tiempo según el contrato, evita financiar ese saldo; si paga solo el mínimo, el resto puede generar intereses.",
"El límite aprobado no es una meta de gasto y el pago puntual no borra la necesidad de proteger datos y revisar el estado de cuenta."],
"Compra C$3,000 → pago total según fecha", ["Tasa y cargos por escrito", "Pago dentro del plazo", "Límite ≠ ingreso"], "Usa crédito solo si la cuota cabe después de lo esencial"),
(1,6): ("Fondo según gastos esenciales", [
"El sueldo neto de Marta es C$18,000, pero su fondo se calcula con lo que necesita para vivir, no con todo el salario.",
"Sus gastos esenciales suman C$12,000 al mes; una meta inicial de un mes es C$12,000 y tres meses equivalen a C$36,000.",
"Si aparta C$1,000 mensuales, avanza sin comprometer el alquiler ni dejar de pagar la deuda mínima.",
"La cifra adecuada depende de estabilidad laboral, dependientes, salud y acceso a apoyo; revisa la meta cuando cambien esas condiciones."],
"C$12,000 × 3 meses = C$36,000", ["Inicio · un mes C$12,000", "Meta orientativa · tres meses", "Aporte sostenible C$1,000/mes"], "Reserva líquida y separada; no la expongas a volatilidad"),
(1,7): ("Cobertura frente a un imprevisto", [
"Con C$18,000 netos, Carlos compara una póliza cuyo pago mensual sería C$650 con el costo que asumiría si ocurre el evento cubierto.",
"Antes de firmar revisa deducible, límites, exclusiones, espera, renovación y el proceso real de reclamación.",
"Una prima de C$650 cabe en su presupuesto solo si no desplaza comida, transporte al trabajo, pagos mínimos ni el aporte a la reserva.",
"El seguro transfiere ciertos riesgos bajo condiciones; no sustituye el fondo de emergencia ni garantiza que toda pérdida quede cubierta."],
"Prima C$650/mes ↔ deducible y límite", ["Evento cubierto", "Exclusiones", "Costo que sigue a tu cargo"], "Lee contrato y ejemplos de reclamación antes de pagar"),
(1,8): ("Meta con fecha y aporte", [
"Sofía recibe C$18,000 netos y quiere pagar una formación de C$24,000 dentro de doce meses.",
"Ya tiene C$6,000 separados; faltan C$18,000, así que el aporte necesario es C$1,500 mensuales sin contar rendimientos.",
"Al compararlo con su flujo libre de C$3,500, la meta cabe si mantiene C$1,000 para emergencia y C$1,000 para obligaciones próximas.",
"Si el aporte no cabe, cambia el plazo, el costo o la meta; no presupongas una rentabilidad para cerrar la brecha."],
"(C$24,000 − C$6,000) ÷ 12 = C$1,500/mes", ["Meta con fecha", "Fondo actual C$6,000", "No cuentes rendimiento incierto"], "Aporte realista antes que promesa de retorno"),
(1,9): ("Un hábito pequeño que libera margen", [
"El salario neto de Diego es C$18,000 y sus movimientos muestran tres suscripciones que ya no usa, por C$350 al mes.",
"Cancelarlas no crea riqueza por sí sola, pero libera C$350 cada mes: C$4,200 si mantiene el cambio durante un año.",
"Puede asignar ese flujo a una deuda cara, una reserva o una habilidad que aumente sus ingresos; registra cuál eligió y revisa el resultado.",
"La decisión evita culpa y se centra en el destino del dinero, no en recortar algo que sí aporta bienestar."],
"C$350 × 12 = C$4,200/año", ["Detectar gasto sin valor", "Liberar flujo mensual", "Asignarlo a una meta concreta"], "El hábito es revisar; el destino lo eliges tú"),
(1,10): ("Plan personal que se puede sostener", [
"Elena recibe C$18,000 netos, paga C$14,500 en gastos y cuotas y dispone de C$3,500 antes de asignar metas.",
"Este mes separa C$1,000 para completar la reserva, C$1,000 para una formación y C$1,500 queda como margen hasta confirmar los próximos vencimientos.",
"Cuando la reserva esté completa, puede redirigir una parte del aporte a inversión diversificada o a probar un servicio, siempre con un límite de pérdida.",
"El plan cambia si cambia el salario, la familia o los precios; su ventaja es mostrar qué decisión se financia y qué dinero sigue protegido."],
"C$18,000 − C$14,500 = C$3,500", ["Reserva primero", "Habilidad/producto después", "Inversión con plazo y riesgo"], "Revisar al cobrar y al cierre de cada mes"),

(2,1): ("Aportes y crecimiento compuesto", [
"Después de cubrir sus pagos y mantener una reserva, Julia aporta C$1,000 al final de cada mes durante un año.",
"Con una tasa hipotética de cero coma cinco por ciento mensual, la fórmula de aportes periódicos estima cerca de C$12,336 antes de cargos e impuestos.",
"Sin rendimiento habría aportado C$12,000; la diferencia ilustrativa depende de que la tasa se mantenga y de que cada abono pueda capitalizarse.",
"La tasa es un supuesto matemático, no una oferta ni una ganancia garantizada; las pérdidas y comisiones también cambian el resultado."],
"C$1,000 × ((1.005^12 − 1) ÷ 0.005) ≈ C$12,336", ["Aportes propios C$12,000", "Rendimiento supuesto", "Revisar cargos y riesgo"], "Reinvertir solo ganancias efectivamente realizadas"),
(2,2): ("Regla del 72 sin promesas", [
"María puede separar C$500 mensuales de su sueldo para una meta lejana, pero la regla del setenta y dos no calcula sus aportes.",
"Si una inversión hipotética rindiera seis por ciento anual constante, setenta y dos dividido entre seis da unos doce años para duplicar un saldo inicial.",
"La regla omite impuestos, comisiones, aportes nuevos y cambios de mercado; no dice cuánto tendrá María ni cuándo podrá retirarlo.",
"Úsala como estimación mental para comparar supuestos, nunca como promesa de duplicación o motivo para asumir más riesgo."],
"72 ÷ 6% ≈ 12 años", ["Estimación, no fecha segura", "No incluye aportes", "No incluye costos ni pérdidas"], "Aporte mensual C$500 es otro cálculo"),
(2,3): ("Ahorro periódico con interés", [
"Pedro destina C$500 de su sueldo al mes a una meta de un año y mantiene el dinero en un producto cuya tasa y disponibilidad revisó.",
"A cero coma cuatro por ciento mensual hipotético, doce aportes al final de cada mes sumarían aproximadamente C$6,135 antes de cargos.",
"De esa cifra, C$6,000 son sus depósitos; el resto es una estimación condicionada a la tasa, el calendario y la reinversión.",
"Si necesita el dinero antes, la liquidez y las penalidades pueden pesar más que unos puntos de rendimiento."],
"C$500 × ((1.004^12 − 1) ÷ 0.004) ≈ C$6,135", ["Depósitos C$6,000", "Tasa ilustrativa 0.4%/mes", "Saldo sujeto a condiciones"], "Primero empata el plazo con la meta"),
(2,4): ("Elegir dónde guardar cada meta", [
"El sueldo neto de Lucía es C$18,000 y guarda C$12,000 para una reparación que podría necesitar en cuatro meses.",
"Para esa meta prioriza acceso, seguridad y condiciones de retiro; una tasa promocional no compensa un bloqueo que la deje sin dinero.",
"El ahorro para una meta de cinco años puede evaluarse distinto, siempre que la opción y el riesgo correspondan al plazo y a la regulación aplicable.",
"Separa el fondo cercano del dinero de largo plazo para no vender una inversión en mal momento por una factura inmediata."],
"Meta próxima → liquidez | Meta lejana → comparar plazo", ["Reparación · 4 meses", "Fondo protegido", "Revisar tasa neta y retiro"], "La cuenta se elige por propósito, no por anuncio"),
(2,5): ("La inflación cambia la meta", [
"Rosa usa C$5,000 al mes en una canasta de gastos y planifica comprarla de nuevo dentro de un año.",
"Si los precios subieran cuatro por ciento en ese periodo, la misma canasta costaría alrededor de C$5,200.",
"Un ahorro que creciera menos que los precios perdería poder de compra, aunque el saldo nominal se vea igual o mayor.",
"La inflación futura no se conoce de antemano; compara escenarios y conserva liquidez para gastos cercanos."],
"C$5,000 × 1.04 = C$5,200", ["Mismo consumo", "Costo futuro supuesto", "Brecha por cubrir"], "4% es supuesto del ejercicio, no pronóstico"),
(2,6): ("P2P conectado a tu presupuesto", [
"Tras cobrar C$18,000, Javier cubre gastos y reserva; solo decide explorar P2P con C$1,000 que puede dejar inmovilizados y perder.",
"En un ejemplo ficticio compra dólares a C$36.70 por dólar: C$1,000 equivalen a unos veintisiete dólares con veinticinco centavos.",
"La plataforma puede emparejar personas y retener el activo en custodia durante el pago, pero Javier confirma fondos en su cuenta antes de liberar.",
"Solo opera si el servicio está permitido, entiende sus comisiones y usa los mecanismos oficiales; no toma dinero de renta, deuda ni emergencia."],
"C$1,000 ÷ C$36.70 ≈ US$27.25", ["Capital de prueba separado", "Custodia y disputa oficial", "Sin pagos de terceros"], "La plataforma facilita el proceso; no garantiza margen"),
(2,7): ("Rotar no equivale a componer", [
"Javier compra el equivalente a C$1,000 a C$36.70 por dólar y, en este escenario ficticio, vende a C$36.95.",
"La diferencia bruta sería C$6.81; si transferencias y retiro cuestan C$4, el neto de la operación sería C$2.81 antes de impuestos y tiempo.",
"Si reinvirtiera ese neto cada mes y cada ciclo repitiera exactamente el mismo porcentaje, C$1,000 llegarían a unos C$1,034 en un año, como ejercicio matemático.",
"El precio, el volumen, la demora, la cuenta bancaria y las comisiones cambian; una pérdida o un bloqueo rompe esa proyección y puede consumir capital."],
"C$1,000 ÷ 36.70 × 36.95 = C$1,006.81 bruto", ["C$6.81 − C$4 = C$2.81 netos", "12 ciclos hipotéticos → C$1,034", "Precio y cargos pueden cambiar"], "Cotizaciones ficticias; no son precio vigente"),
(2,8): ("Pérdida posible en una operación", [
"Aun usando solo C$1,000 de dinero no esencial, el precio puede moverse en contra antes de completar la venta.",
"Una caída de uno por ciento representa C$10; con C$4 de cargos, el resultado aproximado sería una pérdida de C$14.",
"Un pago desde una cuenta ajena, una captura sin abono o presión para salir de la plataforma agrega riesgo que el margen no paga.",
"Detén la orden, verifica el saldo real y usa soporte oficial; nunca liberes activos por una notificación o promesa de la contraparte."],
"C$1,000 × (−1%) − C$4 = −C$14", ["No usar sueldo comprometido", "Captura ≠ liquidación", "Escalar dentro del canal"], "Una caída puede borrar varios ciclos pequeños"),
(2,9): ("Diversificar el destino del excedente", [
"Con C$3,500 de flujo libre, Ana no pone todo en una sola plataforma ni en una sola fecha de retiro.",
"Aparta C$1,000 para la reserva, C$1,500 para una meta de seis meses y solo compara opciones de largo plazo con los C$1,000 restantes.",
"La mezcla reduce el riesgo de necesitar vender todo durante una caída, aunque no elimina pérdidas ni protege contra todos los escenarios.",
"Diversificar también significa separar cuentas, plazos y fuentes de ingreso; revisa costos y acceso antes de automatizar."],
"C$3,500 = C$1,000 + C$1,500 + C$1,000", ["Emergencia · acceso", "Meta · seis meses", "Largo plazo · riesgo aceptado"], "No mezclar capital de prueba con la reserva"),
(2,10): ("Plan mensual con reinversión prudente", [
"Con un sueldo neto de C$18,000, Carlos mantiene primero sus pagos, una reserva líquida y un monto mensual para metas.",
"Solo después asigna C$1,000 a una opción de largo plazo y, si participa legalmente en P2P, limita la prueba a C$500 separados.",
"Las ganancias netas cobradas pueden añadirse al capital; si hay pérdida, la base baja y no se recupera aumentando el riesgo a ciegas.",
"El plan anota objetivo, plazo, costos, límites, fecha de revisión y una condición clara para detenerse."],
"Sueldo → obligaciones → reserva → capital de riesgo", ["Aporte de largo plazo C$1,000", "Prueba P2P máxima C$500", "Revisión mensual y pausa"], "Interés compuesto funciona en alzas y también en pérdidas"),

(3,1): ("Distinguir invertir de gastar", [
"Después de gastos y reserva, a Marta le quedan C$1,000 que no necesitará durante cinco años; ese horizonte permite comparar inversión, no la garantiza.",
"Una compra de C$1,000 para uso inmediato es consumo; una inversión asigna el dinero a un activo con posible retorno y riesgo de pérdida.",
"Si la meta vence el próximo mes, el capital debe mantenerse disponible; no se fuerza una inversión para cumplir una cuota.",
"Antes de transferir, explica de dónde vendría el retorno, qué lo puede reducir y cómo recuperarías el dinero."],
"C$1,000 · meta a 5 años ≠ gasto del mes", ["Objetivo", "Horizonte", "Pérdida que puedes soportar"], "No inviertas dinero de comida, renta o emergencia"),
(3,2): ("Riesgo que cabe en el presupuesto", [
"El salario neto de Isabel es C$18,000; mantiene su reserva aparte y evalúa invertir C$2,000 de una meta lejana.",
"Si el activo cae quince por ciento, el saldo bajaría C$300 y quedarían C$1,700 antes de otros costos.",
"Pregunta si podría mantener el plan sin endeudarse ni vender por necesidad, no solo si tolera ver una cifra roja.",
"Rendimiento esperado no compensa un riesgo que el flujo personal no puede sostener."],
"C$2,000 × 15% = C$300 de caída", ["Saldo tras caída C$1,700", "Plazo largo", "Capacidad de soportar pérdida"], "Escenario ilustrativo, no probabilidad ni pronóstico"),
(3,3): ("Activos con funciones distintas", [
"A Luis le sobran C$2,000 después de separar la renta; no todos los activos cumplen el mismo propósito.",
"Efectivo ofrece acceso, un bono depende del emisor y una acción representa participación cuyo precio puede fluctuar.",
"Combina cada instrumento con el plazo y la pérdida que podría asumir, en lugar de elegir solo por el nombre o una rentabilidad anunciada.",
"La primera pregunta es qué necesidad financiera cubriría ese activo dentro de su plan."],
"C$2,000 → acceso | deuda | participación", ["Liquidez", "Crédito del emisor", "Propiedad y volatilidad"], "Función distinta, riesgo distinto"),
(3,4): ("Costo anual de un fondo", [
"Sofía compara dos fondos para una meta de diez años y ya mantiene por separado el dinero que podría necesitar este año.",
"Sobre C$5,000, una comisión anual de cero coma veinte por ciento equivale a C$10; una de uno por ciento equivale a C$50.",
"La diferencia no predice rendimiento: revisa réplica, diferencial, custodia, liquidez y tratamiento tributario aplicable.",
"El fondo más barato no elimina el riesgo del mercado ni vuelve segura una inversión de corto plazo."],
"C$5,000 × 0.20% = C$10/año", ["Comparar también 1% = C$50", "Réplica y diferencial", "Plazo y liquidez"], "Costos reducen retorno; el mercado puede caer"),
(3,5): ("No depender de una sola apuesta", [
"Del excedente mensual de C$1,000, David decide no concentrarlo todo en una empresa que conoce por redes sociales.",
"Compara exposición por sector, región, moneda y tipo de activo, incluyendo el ingreso que ya depende de su empleo local.",
"Una pérdida de C$200 en una posición concentrada pesa más que si cada exposición tiene un límite razonable, aunque varias inversiones puedan caer juntas.",
"Diversificar ayuda a manejar concentraciones; no garantiza ganancias ni sustituye estudiar cada producto."],
"C$1,000 → sectores | regiones | monedas", ["Limitar concentración", "Revisar correlación", "Aceptar riesgo residual"], "Diversificación no elimina caídas generales"),
(3,6): ("Plazo ligado a la fecha de uso", [
"Laura gana C$18,000 y ahorra C$2,000 para estudios que pagará dentro de un año; esa parte no debe depender de vender acciones tras una caída.",
"El dinero que no necesitará por quince años admite comparar alternativas distintas, según su capacidad de pérdida.",
"Si la meta cercana cae quince por ciento, C$2,000 se convierten en C$1,700 justo antes del pago; el calendario importa tanto como la tasa.",
"Separa los dos objetivos y revisa el plan si cambia la fecha, el ingreso o el costo de estudios."],
"Meta 1 año → liquidez | Meta 15 años → evaluar riesgo", ["C$2,000 − 15% = C$1,700", "Fecha fija protegida", "Horizonte largo separado"], "No financies una fecha cercana con venta incierta"),
(3,7): ("No vender por miedo sin revisar", [
"El sueldo de Roberto cubre sus gastos y tiene una reserva; su inversión de largo plazo de C$2,000 cae diez por ciento.",
"El saldo pasa a C$1,800, pero la caída por sí sola no indica si cambió el objetivo, el activo o la capacidad de asumir riesgo.",
"Revisa la razón original, costos y horizonte; si necesita ese dinero pronto, el problema puede ser que se invirtió con un plazo incorrecto.",
"Evita comprar o vender por pánico y evita también aferrarte a una tesis que ya no tiene evidencia."],
"C$2,000 × 90% = C$1,800", ["Caída observada C$200", "Revisar objetivo y plazo", "No decidir por impulso"], "Una pantalla roja no sustituye el análisis"),
(3,8): ("Comparar comisiones netas", [
"Con C$10,000 de capital a largo plazo, Elena compara un costo anual de uno por ciento con otro de cero coma veinte por ciento.",
"El primero cobra C$100 al año y el segundo C$20; la diferencia de C$80 se acumularía si se repitiera, antes de otros cargos.",
"También mira impuestos locales, diferencial, custodia y el costo de retirar, sin asumir que la tasa más baja dará mejor resultado.",
"Guarda la fuente y la fecha de cada tarifa: cambian entre intermediarios y productos."],
"C$10,000 × (1.00% − 0.20%) = C$80/año", ["Comisión A C$100", "Comisión B C$20", "Comparar costo total"], "La tarifa no es el rendimiento"),
(3,9): ("Una promesa debe pasar la prueba", [
"A Pedro le ofrecen cinco por ciento mensual fijo sobre C$2,000, aunque ese dinero corresponde a varios meses de ahorro.",
"La proyección compuesta daría casi C$3,592 al cabo de doce meses si la tasa se repitiera, una promesa extraordinaria que exige verificación independiente.",
"Pide registro legal, custodia, riesgos, estados auditables y reglas de retiro; testimonios, urgencia o pago para liberar fondos no son evidencia.",
"No envíes dinero mientras no puedas verificar quién lo recibe, qué compras y qué pérdida podrías afrontar."],
"C$2,000 × 1.05^12 ≈ C$3,592", ["Proyección condicional", "Verificar licencia y custodia", "Nunca pagar por desbloquear"], "Una cifra alta no prueba que sea real"),
(3,10): ("Política de inversión con sueldo real", [
"Con C$18,000 netos, Natalia cubre compromisos, conserva la reserva y aporta C$1,000 mensuales a una meta de largo plazo.",
"Su política define objetivo, fecha, productos permitidos, límite de concentración, costos aceptables y una frecuencia trimestral de revisión.",
"Si pierde ingreso o surge una necesidad, pausa aportes nuevos antes de tocar el fondo de emergencia o tomar deuda para invertir.",
"El documento reduce decisiones impulsivas, pero no predice el mercado ni garantiza que se alcance la meta."],
"Sueldo → gastos → reserva → aporte C$1,000", ["Objetivo y fecha", "Límite de riesgo", "Revisión trimestral"], "Pausar es una decisión válida"),

(4,1): ("Probar una idea sin tocar la renta", [
"El sueldo neto de Paula es C$18,000 y su presupuesto deja C$1,000 para aprender o validar una idea, separado de la reserva.",
"Antes de pagar una plataforma completa, identifica una tarea que la gente ya intenta resolver y qué alternativa usa hoy.",
"Limita la prueba inicial a C$300; el resto sigue disponible para gastos y metas mientras no haya evidencia de demanda.",
"Un producto digital puede escalar, pero también cuesta soporte, cobro, impuestos y mejoras."],
"Presupuesto de prueba C$300 ≤ excedente C$1,000", ["Problema comprobable", "Prueba pequeña", "Reserva intacta"], "Escalar solo después de aprender"),
(4,2): ("Problema que alguien pagaría por resolver", [
"Mateo recibe C$18,000 y ofrece organizar horarios de estudio para trabajadores con turnos cambiantes.",
"Entrevista a ocho personas y descubre que seis ya usan hojas dispersas y dos pagarían C$100 por una plantilla sencilla.",
"No construye una aplicación todavía: prueba una plantilla con tres usuarios y registra tiempo ahorrado y errores.",
"Una queja frecuente es una pista; solo el uso y la disposición de pago validan una oportunidad."],
"8 entrevistas → 3 pruebas → medir uso", ["Costo inicial bajo", "Señal de pago", "No asumir demanda"], "La evidencia llega antes que el gasto grande"),
(4,3): ("Validar antes de invertir salario", [
"Elena separa C$400 de su flujo libre para probar una oferta de tutoría en línea que puede prestar fuera de su horario laboral.",
"Publica una descripción clara y ofrece cinco plazas piloto con precio y condiciones transparentes.",
"Si nadie reserva, pregunta qué no encaja antes de gastar C$3,000 en diseño o anuncios; si reservan, entrega y mide satisfacción.",
"Una prueba no debe prometer resultados educativos que no puede respaldar ni ocultar reglas de reembolso."],
"C$400 prueba → reservas → decisión", ["Tope de gasto", "Reservas verificables", "Entregar antes de escalar"], "Interés expresado ≠ venta confirmada"),
(4,4): ("Elegir formato por costo y capacidad", [
"Con C$18,000 de sueldo, Marcos puede probar un servicio de asesoría o una guía descargable, pero dispone de dos horas semanales.",
"El servicio exige tiempo por cliente; el archivo digital cuesta menos por entrega, aunque necesita soporte y actualizaciones.",
"Compara margen, horas, devoluciones y privacidad antes de elegir; no endeudes el hogar para automatizar algo sin ventas.",
"El formato debe servir al problema y a tu capacidad real, no a una imagen de ingreso pasivo."],
"Servicio: horas por cliente | Digital: soporte y mantenimiento", ["Tiempo disponible", "Costo de entrega", "Calidad y reembolso"], "Digital no significa costo cero"),
(4,5): ("Producto mínimo con límite", [
"Rosa reserva C$600 de su excedente, no de la renta, para crear una versión simple de un material de estudio.",
"La primera versión resuelve una sola tarea y se prueba con diez usuarios antes de pagar funciones adicionales.",
"Si tres usuarios pagan C$150, entran C$450 brutos; resta costos de cobro, tiempo y devoluciones antes de juzgar la prueba.",
"El objetivo inicial es aprender qué funciona; no convertir una venta pequeña en promesa de escala."],
"3 × C$150 = C$450 brutos", ["Tope inicial C$600", "Una tarea central", "Medir costo y reembolso"], "No sumar ventas brutas como ganancia"),
(4,6): ("Precio que cubre el trabajo", [
"Marta calcula cuánto cuesta preparar y entregar cada unidad de su plantilla, además de responder preguntas.",
"Si vende a C$200 y cobra C$20 de comisión y C$80 de tiempo y soporte, quedan C$100 antes de impuestos y otros costos.",
"Con cinco ventas mensuales serían C$500 de margen preliminar, no C$1,000 de beneficio; el salario sigue cubriendo el hogar.",
"Prueba el precio con clientes y explica condiciones, límites y reembolsos antes de cobrar."],
"C$200 − C$20 − C$80 = C$100 por unidad", ["Precio claro", "Comisión", "Tiempo y soporte"], "Margen preliminar ≠ ingreso neto personal"),
(4,7): ("Automatizar después de comprobar", [
"Con ventas pequeñas, Diego dedica cuatro horas semanales a enviar archivos y responder dudas.",
"Una herramienta de C$300 mensuales solo conviene si reduce tareas medibles sin crear fallas que dañen al cliente.",
"Prueba con una orden y una devolución ficticias; conserva un canal humano y una copia de los registros.",
"Si el ahorro de tiempo no compensa el costo o la herramienta expone datos, cancela y vuelve al proceso simple."],
"Costo C$300/mes ↔ horas realmente ahorradas", ["Probar", "Auditar entrega", "Mantener salida manual"], "Automatización con reversa y control"),
(4,8): ("Anuncios con costo máximo", [
"Del sueldo, Camila aparta C$500 para una prueba de anuncios y no aumenta ese monto hasta ver ventas cobradas.",
"Si gasta C$500 y obtiene cinco clientes, el costo de adquisición observado es C$100 por cliente.",
"Si cada venta deja solo C$80 antes de soporte, la campaña pierde C$20 por cliente; más tráfico aumentaría la pérdida.",
"Detén el anuncio, mejora la oferta o el canal orgánico y vuelve a medir con datos comparables."],
"C$500 ÷ 5 clientes = C$100 por cliente", ["Margen por venta C$80", "Adquisición C$100", "Pausar antes de escalar"], "Visitas no son ventas ni ganancia"),
(4,9): ("Soporte que protege el ingreso", [
"Luis vende una guía por C$250; reserva tiempo para responder y separa una parte para devoluciones válidas.",
"De diez compradores, dos reportan una instrucción confusa; corregirla cuesta menos que ocultar la queja o culpar al usuario.",
"Registra tipo de problema, tiempo de respuesta y reembolso, sin guardar datos de pago innecesarios.",
"La reputación se construye con entrega clara y solución honesta, no con reseñas compradas."],
"10 ventas → 2 incidencias → corregir causa", ["Respuesta", "Reembolso", "Mejora y privacidad"], "El soporte también tiene costo"),
(4,10): ("Lanzamiento en pequeño", [
"Con C$1,000 de excedente máximo, Sara planifica entrevistas, una prueba pagada y una página sencilla en cuatro semanas.",
"Gasta C$200 en la prueba y reserva C$300 para reembolsos, dejando C$500 sin comprometer hasta ver ventas cobradas.",
"Si el costo por cliente supera el margen o aparecen fallas, pausa; si el servicio funciona, reinvierte una parte de la ganancia neta.",
"El sueldo sostiene el hogar mientras el producto demuestra si puede sostenerse por sí mismo."],
"C$1,000 = C$200 prueba + C$300 reserva + C$500 sin comprometer", ["Semana 1 · escuchar", "Semana 2 · probar", "Semana 3–4 · medir"], "Reinvertir solo después de costos y devoluciones"),

(5,1): ("Flujo antes de repartir", [
"El salario de Ana es C$18,000 y su servicio de fin de semana vende ocho trabajos a C$500 cada uno.",
"Entran C$4,000 brutos; materiales cuestan C$1,400 y cobros C$200, por lo que quedan C$2,400 antes de impuestos y de valorar su tiempo.",
"No transfiere todo a su bolsillo: registra costos, reserva obligaciones del negocio y acuerda una parte de reinversión.",
"La venta no es ganancia hasta descontar costos, devoluciones, tiempo y compromisos."],
"8 × C$500 − C$1,400 − C$200 = C$2,400", ["Ventas brutas C$4,000", "Costos directos C$1,600", "Pendiente impuestos y trabajo"], "Caja del negocio separada del salario"),
(5,2): ("Embudo y tiempo del estudiante", [
"Con su empleo, Joel dedica una hora diaria a promocionar un servicio de fin de semana.",
"Cien personas ven la oferta, diez preguntan y tres pagan C$400; son C$1,200 brutos y una conversión de tres ventas por cien visitas.",
"Si responder los mensajes consume seis horas, mide también tiempo y margen antes de comprar más anuncios.",
"Mejora el paso donde se pierden clientes sin presionar ni enviar mensajes a quien no dio permiso."],
"100 visitas → 10 consultas → 3 ventas", ["3% visita a venta", "Ingreso bruto C$1,200", "Medir horas y costos"], "No confundir consultas con cobros"),
(5,3): ("Cobro internacional neto", [
"El producto de Marta genera una venta equivalente a C$1,000, pero el proveedor de pagos y la conversión aplican cargos.",
"Con una comisión hipotética de cinco por ciento y C$20 de conversión, recibe C$930 antes de impuestos y devoluciones.",
"Compara liquidación, moneda, contracargo, plazo y documentos; una cifra anunciada no es el dinero final en la cuenta.",
"Usa el canal permitido en tu país y comunica al cliente el precio total y la política de reembolso."],
"C$1,000 − C$50 − C$20 = C$930", ["Tarifa hipotética 5%", "Conversión C$20", "Confirmar fecha de abono"], "Tarifas varían por proveedor y país"),
(5,4): ("Registro que muestra la ganancia", [
"El salario personal de Elena es C$18,000; su servicio registra C$4,000 cobrados y C$1,600 en costos directos.",
"Anota fecha, comprobante, categoría y cuenta; separa ventas, costo, comisión, impuesto estimado y retiro de la dueña.",
"Los C$2,400 restantes no son automáticamente utilidad distribuible: faltan obligaciones, devoluciones y valoración del trabajo.",
"Conciliar el banco al cierre evita gastar dos veces dinero que está comprometido."],
"C$4,000 − C$1,600 = C$2,400 antes de obligaciones", ["Cobrado", "Costo y comisión", "Reserva antes de retiro"], "Registro completo antes de reinvertir"),
(5,5): ("No mezclar sueldo y negocio", [
"Daniel cobra C$18,000 por su empleo y además recibe C$2,000 de ventas del pequeño servicio.",
"Deposita cada flujo en registros separados y define un retiro personal fijo solo después de cubrir costos y obligaciones del negocio.",
"Si usa C$500 del negocio para una cuenta doméstica, lo registra como retiro del dueño, no como gasto operativo.",
"La separación muestra si el negocio genera valor o si solo está consumiendo el sueldo."],
"Salario C$18,000 | ventas C$2,000 | retiro C$500", ["Dos cuentas o registros", "Retiro identificado", "Reserva de negocio"], "No usar fondos de clientes para gastos personales"),
(5,6): ("Automatizar con ahorro verificable", [
"Marta gasta cuatro horas semanales en enviar confirmaciones manuales y gana C$18,000 en su trabajo principal.",
"Una herramienta cuesta C$300 al mes; solo tiene sentido si ahorra más valor que ese costo y no empeora el servicio.",
"Durante dos semanas mide horas, errores y consultas antes y después, y prueba cómo cancelar o exportar los datos.",
"Si el ahorro no aparece, cancela; el sueldo no debe subsidiar para siempre una herramienta que no aporta."],
"C$300/mes ↔ horas y errores evitados", ["Medición previa", "Prueba reversible", "Cancelar si no conviene"], "Automatizar no es sinónimo de ahorrar"),
(5,7): ("Contratar sin ahogar la caja", [
"Con C$18,000 de salario, Jorge evalúa contratar diez horas de apoyo a C$120 por hora para su negocio.",
"El costo mensual sería C$1,200 más cargos aplicables; solo puede comprometerlo si las ventas cobradas y la reserva lo sostienen.",
"Define tarea, horario, calidad, confidencialidad, pago y obligaciones laborales locales antes de delegar.",
"No cuentes una venta esperada como caja disponible para pagar a alguien."],
"10 horas × C$120 = C$1,200 + obligaciones", ["Tarea y alcance", "Caja confirmada", "Acuerdo y cumplimiento"], "Primero mide el cuello de botella"),
(5,8): ("Métricas que hablan del dinero real", [
"El servicio de Sofía factura C$5,000 en un mes, pero cobra C$4,500 y gasta C$2,000 en costos directos.",
"Su margen preliminar sobre lo cobrado es C$2,500 antes de gastos fijos, impuestos, devoluciones y pago por su tiempo.",
"Registra ventas cobradas, margen por unidad, costo de adquisición, recompra y días de cobro, no solo seguidores.",
"Cada métrica debe cambiar una decisión concreta; si no, deja de recopilarla."],
"C$4,500 cobrados − C$2,000 costos = C$2,500", ["Cobrado ≠ facturado", "Margen preliminar", "Tiempo de cobro"], "Resultado después de todas las obligaciones"),
(5,9): ("Escalar sin poner en riesgo el sueldo", [
"Con C$18,000 de empleo, Andrés limita su primera campaña a C$500 y registra el margen de cada venta.",
"Si cada cliente deja C$250 netos y llegan tres clientes, hay C$750 para evaluar, no una garantía de repetición.",
"Sube el presupuesto de C$500 a C$600 solo si entrega, soporte y caja siguen bajo control; conserva el resto del sueldo para el hogar.",
"Escala por pruebas pequeñas y detente cuando baje la calidad o el costo de conseguir clientes supere el margen."],
"C$500 prueba → medir margen → subir solo C$100", ["Calidad estable", "Caja disponible", "Señal de pausa"], "No financiar crecimiento con deuda de consumo"),
(5,10): ("De sueldo a patrimonio sin saltarse pasos", [
"Con C$18,000 netos, Elena cubre gastos, elimina atrasos y completa una reserva antes de ampliar su negocio o invertir.",
"Si un mes el negocio deja C$2,000 netos después de costos y obligaciones, asigna C$500 a reserva del negocio, C$500 a formación y C$1,000 a una meta patrimonial de largo plazo.",
"Los aportes y ganancias reinvertidas pueden crecer con el tiempo, pero también pueden bajar; no se compromete dinero de gastos próximos.",
"Cada mes reconcilia, revisa el riesgo y decide si reinvierte, retira o pausa según resultados cobrados."],
"C$2,000 netos → C$500 reserva + C$500 formación + C$1,000 meta", ["Primero caja y obligaciones", "Después reinversión", "Riesgo y fecha por escrito"], "Patrimonio crece con excedente sostenible, no con promesas"),
}


FORMULA_CUES = {(1, 5): 2, (3, 9): 2, (4, 5): 2, (5, 5): 2, (5, 9): 2}
EXTRA_CARDS = {
    (1, 5): ["Tasa y cargos", "Fecha límite"],
    (3, 9): ["Promesa fija 5% mensual", "Verificar antes de enviar"],
    (4, 5): ["Diez usuarios", "Una tarea principal"],
    (5, 5): ["Cuenta separada", "Retiro del dueño identificado"],
    (5, 9): ["Tres clientes", "Margen cobrado"],
}

def board_html(title: str, entry: tuple, formula_cue: int = 1, lesson_key=None) -> str:
    _, _, formula, cards, insight = entry
    esc = lambda s: (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    if formula.startswith("C$18,000") or formula.startswith("Sueldo"):
        start = "C$18,000 netos · presupuesto del estudiante"
    elif formula.startswith("Capital"):
        start = "Capital disponible después de gastos y reserva"
    else:
        start = "Sueldo neto · ejemplo ilustrativo"
    if "÷" in formula or "×" in formula or "−" in formula or "→" in formula or "≈" in formula or "|" in formula:
        formula_html = f"<div class='formula' data-at='{formula_cue}'>{esc(formula)}</div>"
    else:
        formula_html = f"<div class='insight' data-at='1'>{esc(formula)}</div>"
    extras = "".join(f"<span data-at='1'>{esc(label)}</span>" for label in EXTRA_CARDS.get(lesson_key, []))
    extra_html = f"<div class='concepts'>{extras}</div>" if extras else ""
    spans = "".join(f"<span data-at='2'>{esc(label)}</span>" for label in cards)
    return (f"<div class='big'>{esc(title)}</div>"
            f"<div class='case-value' data-at='0'>{esc(start)}</div>"
            f"{extra_html}{formula_html}<div class='concepts'>{spans}</div>"
            f"<div class='insight' data-at='3'>{esc(insight)}</div>")


def num_words(number: int) -> str:
    units = ["cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve",
             "diez", "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete",
             "dieciocho", "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro",
             "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
    tens = {30: "treinta", 40: "cuarenta", 50: "cincuenta", 60: "sesenta", 70: "setenta", 80: "ochenta", 90: "noventa"}
    hundreds = {100: "cien", 200: "doscientos", 300: "trescientos", 400: "cuatrocientos",
                500: "quinientos", 600: "seiscientos", 700: "setecientos", 800: "ochocientos", 900: "novecientos"}
    def under1000(n: int) -> str:
        if n < 30: return units[n]
        if n < 100:
            base = n // 10 * 10
            return tens[base] + (" y " + units[n % 10] if n % 10 else "")
        if n == 100: return "cien"
        base = n // 100 * 100
        return (hundreds[base] if base in hundreds else "ciento") + (" " + under1000(n % 100) if n % 100 else "")
    if number < 1000: return under1000(number)
    thousands, remainder = divmod(number, 1000)
    prefix = "mil" if thousands == 1 else under1000(thousands) + " mil"
    return prefix + (" " + under1000(remainder) if remainder else "")


def speech_currencies(text: str) -> str:
    import re
    def render(match):
        currency, raw = match.group(1), match.group(2).replace(",", "")
        if "." in raw:
            whole, decimal = raw.split(".", 1)
            amount = num_words(int(whole)) + " dólares con " + num_words(int(decimal)) + " centavos" if currency == "US$" else num_words(int(whole)) + " córdobas con " + num_words(int(decimal)) + " centavos"
        else:
            amount = num_words(int(raw)) + (" dólares" if currency == "US$" else " córdobas")
        return amount
    return re.sub(r"(US\$|C\$)([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)", render, text)


def main() -> None:
    if len(CASES) != 50:
        raise SystemExit(f"Se requieren 50 casos, hay {len(CASES)}")
    for (module, lesson), entry in sorted(CASES.items()):
        path = ROOT / f"m{module:02d}" / f"l{lesson:02d}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        step = data["steps"][10]
        title, sentences, _, _, _ = entry
        if len(sentences) != 4:
            raise SystemExit(f"M{module}L{lesson}: el caso debe tener cuatro frases")
        step["title"] = title
        spoken = list(sentences)
        if not any(token in spoken[0].lower() for token in ("sueldo", "salario", "c$18,000")):
            spoken[0] = "Con un sueldo neto ilustrativo de C$18,000, " + spoken[0][0].lower() + spoken[0][1:]
        step["say"] = " ".join(speech_currencies(sentence) for sentence in spoken)
        step["board"] = board_html(title, entry, FORMULA_CUES.get((module, lesson), 1), (module, lesson))
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("50 casos salariales actualizados con pizarras sincronizadas (data-at explícito).")

if __name__ == "__main__":
    main()

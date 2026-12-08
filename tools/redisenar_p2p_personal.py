#!/usr/bin/env python3
"""Enseña P2P desde el presupuesto, el tipo de cambio, el interés compuesto y el riesgo."""
import json
from pathlib import Path
from casos_sueldo_m1_m5 import speech_currencies
ROOT=Path(__file__).resolve().parents[1]/"app"/"content"

# Título, cuatro frases orales, tres notas cortas y su momento de aparición.
LESSONS={
6:[
("Del sueldo al mercado P2P",[
"¡Bienvenido a la clase 6 del módulo 2! Hoy veremos «Comerciante P2P: cómo funciona el mercado».",
"Partimos de un sueldo neto ilustrativo de C$18,000: primero van vivienda, comida, cuotas y reserva; solo después se evalúa capital disponible.",
"P2P conecta a personas que compran y venden divisas mediante una plataforma con reglas, tarifas y un mecanismo de disputa.",
"La plataforma facilita el encuentro, pero no garantiza un precio favorable, una ganancia ni la legalidad de cada operación."], ["Sueldo → obligaciones → excedente", "Comprador ↔ reglas ↔ vendedor", "Intermediación ≠ rendimiento"], [2,3,4]),
("Qué intercambian las personas",[
"Una persona ofrece vender una moneda y otra acepta comprarla; el anuncio muestra monto, precio, método de pago y límites.",
"Si recibes córdobas y quieres comparar una meta en dólares, calcula primero cuántos córdobas salen y cuántos dólares llegarían.",
"No confundas el tipo de cambio anunciado con el efectivo final: diferencial, cargos bancarios, límites y demora cambian el costo.",
"Compara el resultado neto con una alternativa segura para tu objetivo, sin tratar una cotización como promesa."], ["Oferta · monto · método", "Precio de compra ≠ precio de venta", "Comparar costo final"], [0,1,2]),
("Leer precio y diferencial",[
"Una cotización ficticia puede comprar dólares a C$36.70 y venderlos a C$36.95; no representa el precio vigente.",
"Con C$1,000 se obtienen cerca de US$27.25 al precio de compra; al revender, el diferencial puede ser menor que las tarifas.",
"Pide o calcula el precio de salida antes de ordenar y confirma si el banco aplica una conversión distinta.",
"Si el margen neto no supera costos y riesgos de forma justificable, no hay razón para operar."], ["C$1,000 ÷ 36.70 ≈ US$27.25", "Compra 36.70 · venta 36.95", "Cotización ficticia"], [1,2,3]),
("Qué sí hace la plataforma",[
"Una plataforma puede publicar ofertas, validar identidad, mostrar límites y retener temporalmente un activo mientras se confirma el pago.",
"La custodia reduce ciertos engaños, pero no evita errores del banco, cuentas revisadas, disputas ni cambios del mercado.",
"Antes de registrarte, revisa quién opera el servicio, en qué países funciona, cómo cobra y qué reglas de retiro aplica.",
"No uses un servicio que no puedas verificar o que te pida salir a mensajería o pagos externos."], ["Identidad y reglas", "Custodia temporal", "Disputa y retiro"], [0,1,3]),
("Elegir una oferta compatible",[
"Una oferta con mejor precio puede tener límites incompatibles con tu capital, método bancario o horario de cobro.",
"Con un excedente personal de C$1,000, descarta órdenes mínimas mayores y revisa si la contraparte acepta tu vía de pago a tu nombre.",
"Lee el historial con cautela: opiniones ayudan a filtrar, pero no sustituyen verificar cada abono en tu propia cuenta.",
"No aumentes el monto solo porque una oferta se ve atractiva o porque alguien anuncia urgencia."], ["Monto compatible", "Cuenta propia", "Sin presión"], [0,1,3]),
("Secuencia segura de una orden",[
"Primero compara oferta y términos; luego abre la orden dentro de la plataforma y confirma el monto reservado.",
"Envía el pago únicamente al titular indicado en el flujo permitido y guarda el comprobante sin publicar datos sensibles.",
"Confirma el abono en la cuenta bancaria, no en una captura; solo entonces sigue el botón de liberación de la propia plataforma.",
"Si un paso difiere de las instrucciones, detén la operación y solicita ayuda por el canal oficial."], ["Abrir orden", "Pagar según términos", "Verificar abono → liberar"], [0,1,2]),
("Calcular margen antes de operar",[
"Javier separa C$1,000 que no necesita para gastos y compara compra a C$36.70 con venta a C$36.95.",
"La diferencia bruta sería C$6.81; si transferencias y retiro cuestan C$4, quedarían C$2.81 antes de impuestos y tiempo.",
"Un cargo inesperado de C$5 convertiría ese margen en pérdida, así que anota costos de entrada, salida y espera.",
"No midas éxito por el volumen movido: el dato útil es resultado neto conciliado."], ["Bruto C$6.81", "Cargos C$4", "Neto C$2.81 antes de otros costos"], [0,1,2]),
("Proteger tu sueldo y tus datos",[
"Separa la cuenta de pago del dinero de renta, comida y emergencia; una orden abierta puede inmovilizar saldo durante horas o días.",
"Activa autenticación fuerte, revisa el dominio y nunca compartas contraseñas, códigos de un solo uso o acceso remoto.",
"No recibas ni envíes fondos para terceros: podrías quedar implicado en una disputa aunque no conozcas su origen.",
"Si el proceso requiere saltarte controles o usar una cuenta prestada, cancela y consulta las reglas."], ["Necesidades protegidas", "Acceso propio", "Sin fondos de terceros"], [0,1,3]),
("La presión no mejora el precio",[
"Un comprador te escribe que la oferta vence en cinco minutos y ofrece un pago extra si sales del canal.",
"Esa urgencia no aumenta el margen calculado y sí elimina el registro de la plataforma y su proceso de disputa.",
"Conserva la conversación, no abras enlaces y reporta la solicitud desde la orden oficial.",
"Una oportunidad legítima permite verificar términos y fondos sin pedir secretos ni cambiar de canal."], ["Urgencia", "Canal externo", "Pausa y reporta"], [0,1,3]),
("Reglas locales y bancarias",[
"Antes de operar, confirma que el servicio, la actividad y el método de pago sean permitidos donde resides.",
"Las entidades pueden pedir origen de fondos, revisar movimientos o limitar una cuenta; no intentes evitarlo con datos falsos o cuentas ajenas.",
"Guarda registros de precio, contraparte, cargos y comprobantes, y pregunta a un profesional sobre obligaciones tributarias locales.",
"Si no entiendes la regla o el origen del dinero, no completes la operación."], ["Servicio permitido", "Origen documentado", "Impuestos por verificar"], [0,1,3]),
("Caso: sueldo y primera orden",[
"Javier cobra C$18,000, paga sus gastos y aparta la reserva; solo considera C$1,000 de excedente como prueba que puede perder.",
"Compra a la cotización ficticia de C$36.70 y calcula unos US$27.25, sin confundir el activo en custodia con saldo disponible.",
"Antes de aceptar la venta, calcula diferencial y cargos; si el neto es C$2.81, decide si compensa tiempo, riesgo y reglas.",
"Si el pago llega de un tercero o no aparece en su banco, Javier no libera y abre disputa oficial."], ["Excedente C$1,000", "Cotización ficticia", "Neto C$2.81", "Pago ausente → no liberar"], [0,1,2,3]),
("Decidir si participar",[
"Escribe cuánto puedes perder sin atrasarte, qué divisa cambiarías, cuánto cobran y cuál sería tu condición de pausa.",
"Verifica identidad, titular de pago, canal, custodia, límites, plazo de retiro y procedimiento para disputar.",
"Haz primero una prueba pequeña solo si la actividad está permitida y puedes documentarla; una prueba exitosa no asegura la siguiente.",
"También puedes decidir no participar y dirigir el excedente a reserva, deuda o una inversión regulada acorde con tu horizonte."], ["Límite de pérdida", "Proceso verificable", "No participar también es decidir"], [0,1,3]),
],
7:[
("Rotación y compuesto: no son lo mismo",[
"¡Bienvenido a la clase 7 del módulo 2! Hoy veremos «Plataformas P2P y rotación de capital».",
"Si después del sueldo quedan fondos no comprometidos, una operación terminada podría dejar capital para otro ciclo, pero solo el neto cobrado se puede reinvertir.",
"El interés compuesto modela crecimiento sobre una base que cambia; repetir órdenes no convierte el margen en rendimiento seguro.",
"Comisiones, tipo de cambio, retrasos y pérdidas también se acumulan cuando aumenta la frecuencia."], ["Excedente disponible", "Neto cobrado → nueva base", "Pérdidas también se acumulan"], [2,3,4]),
("Capital de trabajo no es ahorro",[
"Una orden abierta puede dejar C$1,000 inmovilizados mientras el sueldo ya se destinó a otras obligaciones.",
"Ese dinero es capital de trabajo en tránsito, no ganancia ni fondo disponible para la siguiente factura.",
"Estima cuánto tardan pago, liberación y retiro, y mantén límite de órdenes que puedas comprobar personalmente.",
"Si el plazo real supera tu margen de seguridad, reduce monto o no abras la operación."], ["Orden abierta", "Fondos inmovilizados", "No contarlos dos veces"], [0,1,3]),
("Margen real después de cargos",[
"Supongamos una compra de C$1,000 a C$36.70 por dólar y una venta posterior a C$36.95; son precios inventados.",
"El monto convertido produciría cerca de C$1,006.81 antes de cargos: un margen bruto de C$6.81.",
"Si transferencias y retiro cuestan C$4, el neto queda en C$2.81, antes de impuestos, tiempo o una disputa.",
"La siguiente orden debe empezar con el capital que vuelve y el resultado realmente conciliado, no con una captura."], ["Venta bruta C$1,006.81", "Margen C$6.81", "Después de C$4 → C$2.81"], [0,1,2]),
("Medir el tiempo del ciclo",[
"Cuenta el tiempo desde que reservas fondos hasta que el banco confirma y puedes retirar legalmente el saldo.",
"Una operación con C$2.81 de neto que inmoviliza C$1,000 por varios días puede rendir menos que una alternativa líquida.",
"Anota horas, interrupciones, revisión bancaria y tiempo dedicado; no apresures una confirmación para aumentar rotación.",
"Un ciclo rápido no es mejor si aumenta errores o deja dinero sin verificar."], ["Reserva", "Confirmación", "Retiro disponible"], [0,1,3]),
("Riesgo de precio entre compra y venta",[
"El tipo de cambio puede cambiar mientras esperas que el pago se liquide y la plataforma cierre la orden.",
"Una variación adversa de uno por ciento sobre C$1,000 representa C$10, más que el margen de C$2.81 del ejemplo.",
"Define cuánto movimiento soportas y cuándo pausar; no uses una operación repetida como cobertura automática.",
"Nunca compres volumen que no podrías mantener si el precio cae o el retiro se demora."], ["Margen ejemplo C$2.81", "Variación 1% = C$10", "Pérdida potencial > margen"], [0,1,3]),
("Límites y controles de plataforma",[
"Las plataformas y los bancos pueden solicitar identidad, limitar órdenes o revisar el origen de los fondos.",
"Lee tarifas y términos antes de publicar; no dividas pagos para evadir controles ni uses cuentas prestadas.",
"Si te piden documentación, responde por el canal oficial y pausa nuevas órdenes mientras se aclara el estado.",
"Una actividad rentable en una hoja no es operable si no cumple las condiciones reales del servicio."], ["Identidad", "Límites y tarifas", "Cumplir antes de escalar"], [0,1,3]),
("Separar capital, saldo y ganancia",[
"Empiezas con C$1,000, recibes C$1,006.81 por venta y pagas C$4 en cargos; el neto teórico es C$1,002.81.",
"No registres C$1,006.81 como ganancia: C$1,000 siguen siendo capital y C$4 salieron en costos.",
"Conciliar banco, plataforma y comprobantes detecta depósitos pendientes, devoluciones o movimientos duplicados.",
"Solo una diferencia confirmada y libre de obligaciones puede tratarse como resultado realizado."], ["Capital C$1,000", "Cargos C$4", "Neto estimado C$2.81"], [0,1,3]),
("Una prueba con límite propio",[
"Si decides probar, elige un monto que no afecte renta, deuda, reserva ni metas cercanas; por ejemplo, C$500 de excedente no comprometido.",
"Registra un ciclo completo y confirma cada paso antes de repetir, sin aumentar por una primera operación exitosa.",
"Establece una regla de pausa ante pago de tercero, abono no visible, cambio de condiciones o pérdida máxima.",
"La prueba enseña el proceso; no certifica seguridad ni rentabilidad futura."], ["Prueba C$500", "Un ciclo primero", "Pausa definida"], [0,1,3]),
("Reinvertir neto positivo, no promesas",[
"Si un ciclo dejara C$2.81 netos sobre C$1,000, la tasa matemática sería cerca de cero coma veintiocho por ciento.",
"Repitiendo ese mismo porcentaje cada mes y reinvirtiendo todo, C$1,000 llegarían aproximadamente a C$1,034 en doce meses.",
"Ese cálculo supone precio, liquidez y cargos constantes; una pérdida, impuesto, bloqueo o cambio de tarifa lo modifica.",
"La plataforma puede facilitar nuevas órdenes, pero no fabrica el interés compuesto ni elimina el riesgo."], ["0.28% mensual supuesto", "C$1,000 × 1.0028^12 ≈ C$1,034", "Escenario matemático, no promesa"], [0,1,3]),
("Caso: un ciclo y una reinversión",[
"Con un sueldo neto ilustrativo de C$18,000, Javier usa C$1,000 separados del presupuesto y calcula C$6.81 de margen bruto con la cotización ficticia.",
"Después de C$4 de cargos quedan C$2.81 antes de impuestos; no cuenta el total convertido como ingreso nuevo.",
"Si el neto se reinvierte en ciclos mensuales idénticos, la fórmula aproxima C$1,034 al año, pero las condiciones pueden dejar saldo menor o pérdida.",
"El tablero conserva compra, venta, cargos, fecha y fondos confirmados antes de abrir otra orden."], ["Compra/venta", "− C$4 cargos", "C$1,034 solo bajo el supuesto", "Anotar y confirmar cada ciclo"], [0,1,2,3]),
("Indicadores útiles para tu bolsillo",[
"Registra neto por operación, porcentaje de órdenes completadas, días con fondos inmovilizados, cargos y reclamaciones.",
"Compara esos datos con el tiempo dedicado y con el rendimiento de una alternativa de riesgo menor.",
"Si sube el volumen pero también crecen errores, bloqueos o costo por hora, el negocio empeoró aunque el saldo nominal crezca.",
"Usa los indicadores para decidir cuándo detenerte además de cuándo continuar."], ["Neto por ciclo", "Tiempo inmovilizado", "Incidencias y costo horario"], [0,1,3]),
("Decidir si continuar o parar",[
"Antes de repetir, revisa legalidad local, términos, margen después de todos los cargos y dinero que puedes perder.",
"Escribe un límite de capital, un límite de tiempo y una señal concreta de cierre, como una disputa sin resolver.",
"Si el resultado depende de que nunca haya fallos o de conseguir una tasa fija, no es un plan robusto.",
"Puedes redirigir el excedente a una reserva, una habilidad o una cartera diversificada con condiciones más claras."], ["Capital limitado", "Condición de pausa", "Alternativas personales"], [0,1,3]),
],
8:[
("El riesgo sale del presupuesto",[
"¡Bienvenido a la clase 8 del módulo 2! Hoy veremos «Riesgos del comercio P2P y cómo protegerte».",
"El sueldo cubre primero comida, vivienda, cuotas y reserva; el capital P2P nunca sale de un pago que vence pronto.",
"Una transferencia puede demorarse, un tipo de cambio moverse, una cuenta entrar en revisión o una contraparte intentar engañarte.",
"Vamos a reconocer señales de pausa y proteger el patrimonio antes, durante y después de cada orden."], ["Necesidades protegidas", "Excedente limitado", "Riesgo por etapa"], [2,3,4]),
("Contraparte y titular del pago",[
"La orden indica quién compra, quién vende y qué cuenta debe enviar o recibir el pago.",
"Si una persona pide pagar desde una cuenta distinta o cambiar el beneficiario, no aceptes una excepción informal.",
"Un tercero puede reclamar el movimiento y dejar tu saldo bloqueado aunque la orden pareciera terminada.",
"Comprueba titular y método con las reglas de la plataforma; cancela o disputa dentro del canal oficial."], ["Titular verificado", "Cuenta ajena → detener", "Conservar la orden"], [0,1,3]),
("Una captura no es dinero recibido",[
"El comprador envía una imagen de transferencia por C$800 y pide liberar el activo de inmediato.",
"En la cuenta bancaria no aparece ningún abono, así que la captura no demuestra liquidación.",
"No pulses liberar; revisa el saldo directamente, espera el plazo indicado y abre una disputa si corresponde.",
"Nunca compartas claves para que la contraparte supuestamente acelere el depósito."], ["Captura ≠ abono", "Cuenta propia", "No liberar"], [0,1,3]),
("Custodia y disputa tienen límites",[
"El mecanismo de custodia puede retener el activo durante una orden y ayudar a resolver evidencia presentada por ambas partes.",
"No sustituye al banco ni revierte automáticamente una transferencia externa, un error de cuenta o una obligación legal.",
"Lee qué pruebas acepta, cuánto tarda la revisión y qué fondos quedan bloqueados mientras se decide.",
"Si el soporte oficial no responde o la regla es confusa, no abras nuevas órdenes para recuperar lo perdido."], ["Activo retenido", "Revisión de pruebas", "Sin garantía de reembolso"], [0,1,3]),
("Pérdida por cambio de precio",[
"Una prueba de C$1,000 puede perder valor durante la espera aunque el cálculo inicial mostrara un margen positivo.",
"Una caída de uno por ciento equivale a C$10; sumando C$4 de cargos, el escenario pierde C$14.",
"Eso supera varios ciclos hipotéticos de C$2.81 y puede consumir el dinero reservado para otras metas si se usó salario comprometido.",
"Define la pérdida máxima antes de operar y cierra el experimento al alcanzarla."], ["C$1,000 × −1% = −C$10", "−C$4 cargos = −C$14", "Pérdida límite previa"], [0,1,3]),
("Revisión bancaria o bloqueo",[
"Una entidad puede retrasar un depósito, solicitar comprobantes o limitar temporalmente una cuenta.",
"No envíes pagos adicionales a quien prometa desbloquear fondos ni uses cuentas alternas para eludir una revisión.",
"Guarda número de caso y habla con el banco y la plataforma mediante sus canales verificados.",
"Mantén el dinero de gastos mensuales fuera de la actividad para poder cubrir obligaciones durante una demora."], ["Revisión", "Canal verificado", "Gastos esenciales separados"], [0,1,3]),
("Proteger identidad y acceso",[
"Usa una contraseña única, autenticación de dos factores y un equipo que controles para operar.",
"Un supuesto soporte no necesita tu código de acceso, frase de recuperación o control remoto del teléfono.",
"Verifica el dominio antes de iniciar sesión y evita enlaces enviados por una contraparte.",
"Si compartiste un dato, cambia credenciales, cierra sesiones y contacta soporte y banco cuanto antes."], ["Clave única", "Código privado", "Dominio verificado"], [0,1,3]),
("Documentar y resolver una disputa",[
"Conserva ID de orden, cotización, hora, método de pago y mensajes dentro de la plataforma.",
"No edites capturas ni publiques datos personales; presenta evidencia original por el formulario oficial.",
"Describe hechos y monto con claridad, y evita negociar una devolución por fuera mientras el caso está abierto.",
"Registra el desenlace y pausa hasta entender qué falló y si el proceso se permite."], ["Orden y hora", "Evidencia original", "Disputa dentro del canal"], [0,1,3]),
("Reglas, origen de fondos e impuestos",[
"Verifica que la actividad y los proveedores de pago estén permitidos en tu país y bajo tus condiciones de cuenta.",
"No uses dinero de otra persona ni fragmentes transferencias para ocultar origen o evitar límites.",
"Mantén un registro de compras, ventas, tarifas y comprobantes para consultar obligaciones fiscales locales.",
"Si no puedes demostrar procedencia o explicar el tratamiento, detente y busca orientación profesional."], ["Actividad permitida", "Origen verificable", "Registro y consulta"], [0,1,3]),
("Protocolo ante una anomalía",[
"Si el monto, el titular, el banco o la instrucción no coincide, pausa sin liberar ni enviar otro pago.",
"Captura el estado de la orden sin exponer claves y verifica la cuenta directamente.",
"Contacta soporte oficial; si hay un movimiento no autorizado, avisa al banco por su canal verificado.",
"No aceptes una solución que dependa de enviar fondos extra o abandonar la disputa."], ["Pausar", "Verificar", "Reportar"], [0,1,3]),
("Caso: el pago no aparece",[
"Con un sueldo neto de C$18,000, Paula reserva primero sus obligaciones y prueba solo con C$800 de excedente asumible.",
"La contraparte manda una captura, pero el banco de Paula no muestra el abono y el titular no coincide con la orden.",
"Paula no libera, guarda el ID y la evidencia y abre disputa oficial; el costo de perder la venta es menor que liberar sin fondos.",
"La reserva del hogar queda intacta y ninguna urgencia convierte la captura en dinero confirmado."], ["Excedente C$800", "Titular distinto", "Disputa por canal oficial", "Reserva intacta"], [0,1,2,3]),
("Lista de seguridad antes de repetir",[
"Confirma origen del capital, reglas locales, contraparte, precio, tarifas y tiempo de retiro.",
"Verifica que el pago esté liquidado en tu cuenta y que el nombre coincida con la orden.",
"Define un monto máximo, una pérdida máxima y un evento que te obliga a parar.",
"Si un control falla, no repitas por recuperar; protege salario, reserva y acceso a tus cuentas."], ["Capital asumible", "Fondos confirmados", "Límite y pausa"], [0,1,3]),
]
}

def board(title, labels, cues):
    esc=lambda x:str(x).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    nodes="".join(f"<span data-at='{cue}'>{esc(label)}</span>" for label,cue in zip(labels,cues))
    return f"<div class='big'>{esc(title)}</div><div class='concepts'>{nodes}</div>"

def main():
    for lesson, stages in LESSONS.items():
        path=ROOT/"m02"/f"l{lesson:02d}.json"
        data=json.loads(path.read_text(encoding="utf-8"))
        if len(stages)!=12 or len(data.get("steps",[]))!=12:
            raise SystemExit(f"M2L{lesson}: deben existir 12 etapas")
        for i,(title,sentences,labels,cues) in enumerate(stages):
            if len(sentences)!=4 or len(labels) not in (3,4) or len(cues)!=len(labels):
                raise SystemExit(f"M2L{lesson} paso {i+1}: estructura incompleta")
            step=data["steps"][i]
            step["title"]=title
            step["say"]=" ".join(speech_currencies(sentence) for sentence in sentences)
            step["board"]=board(data["title"] if i==0 else title,labels,cues)
        path.write_text(json.dumps(data,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    print("M2L6–M2L8: 36 etapas reescritas desde sueldo personal, conversión P2P, compuesto y seguridad.")

if __name__=="__main__": main()

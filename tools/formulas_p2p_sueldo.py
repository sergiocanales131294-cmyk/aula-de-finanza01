#!/usr/bin/env python3
"""Reescribe los ejemplos de presupuesto y P2P con marcas exactas de sincronía."""
import json
from pathlib import Path
from casos_sueldo_m1_m5 import speech_currencies
ROOT = Path(__file__).resolve().parents[1] / "app" / "content"

def set_step(module, lesson, index, title, say, visual):
    path = ROOT / f"m{module:02d}" / f"l{lesson:02d}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["steps"][index]["title"] = title
    data["steps"][index]["say"] = speech_currencies(say)
    data["steps"][index]["board"] = visual
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

set_step(1, 2, 3, "Apartar un gasto anual",
"Con el sueldo neto de C$18,000, Luis registra por separado lo que paga cada mes y lo que vence una vez al año. Una póliza anual de C$1,200 no cuesta C$1,200 todos los meses, pero debe estar prevista. Divide C$1,200 entre doce y aparta C$100 de cada cobro mensual. Cuando llega la fecha, el dinero ya tiene destino y no desplaza la comida ni la renta.",
"<div class='big'>Apartar un gasto anual</div><div class='case-value' data-at='0'>Sueldo neto C$18,000</div><div class='flow'><span data-at='1'>Factura anual</span><span data-at='2'>Apartado mensual</span></div><div class='formula' data-at='2'>C$1,200 ÷ 12 = C$100/mes</div><div class='insight' data-at='3'>Vencimiento cubierto</div>")

set_step(1, 3, 1, "La base de cálculo",
"Tomemos un sueldo neto de C$18,000: los porcentajes se aplican al dinero recibido, no al salario bruto. La guía cincuenta, treinta y veinte daría C$9,000 para necesidades, C$5,400 para deseos y C$3,600 para ahorro y deuda. En este hogar las necesidades reales suman C$11,800, es decir, C$2,800 más que la referencia; copiar el porcentaje dejaría un presupuesto imposible. Usa la regla como diagnóstico y asigna primero los gastos reales, después ajusta metas y deseos.",
"<div class='big'>La base de cálculo</div><div class='case-value' data-at='0'>Sueldo neto C$18,000</div><div class='formula' data-at='1'>50% C$9,000 · 30% C$5,400 · 20% C$3,600</div><div class='concepts'><span data-at='2'>Necesidades reales C$11,800</span><span data-at='2'>Brecha C$2,800</span></div><div class='insight' data-at='3'>Adapta el porcentaje a tu vida real</div>")

set_step(2, 6, 0, "Del sueldo al mercado P2P",
"¡Bienvenido a la clase 6 del módulo 2! Hoy veremos «Comerciante P2P: cómo funciona el mercado». Si recibes C$18,000 netos, primero cubres gastos, cuotas y reserva; solo un excedente que puedas inmovilizar entra en una prueba. P2P conecta a personas que compran y venden, mientras la plataforma muestra reglas, comisiones y un proceso de disputa. La plataforma facilita el encuentro, pero no crea ganancia, no elimina fraude ni sustituye las normas de tu país.",
"<div class='big'>Comerciante P2P: cómo funciona el mercado</div><div class='flow'><span data-at='1'>Sueldo</span><span data-at='1'>Obligaciones</span><span data-at='1'>Excedente limitado</span></div><div class='concepts'><span data-at='2'>Comprador</span><span data-at='2'>Plataforma y reglas</span><span data-at='2'>Vendedor</span></div><div class='insight' data-at='3'>Intermediación no garantiza rendimiento</div>")

set_step(2, 6, 2, "Comprar y vender con números claros",
"Javier separa C$1,000 que no necesita para pagar obligaciones y revisa una cotización ficticia de C$36.70 por dólar. Con ese monto compraría cerca de US$27.25; el precio mostrado no asegura que pueda revender al mismo tipo de cambio. Antes de confirmar, revisa identidad, método de pago, comisión y custodia de la orden. No acepta pagos de terceros y no libera el activo hasta ver el abono real en su cuenta.",
"<div class='big'>Comprar y vender con números claros</div><div class='case-value' data-at='0'>Capital separado C$1,000</div><div class='formula' data-at='1'>C$1,000 ÷ 36.70 ≈ US$27.25</div><div class='flow'><span data-at='2'>Cotización ficticia</span><span data-at='3'>Custodia en plataforma</span><span data-at='3'>Abono confirmado</span></div><div class='insight' data-at='3'>No liberar por captura ni presión</div>")

set_step(2, 7, 0, "Rotación y compuesto: no son lo mismo",
"¡Bienvenido a la clase 7 del módulo 2! Hoy veremos «Plataformas P2P y rotación de capital». Si después de tu sueldo queda capital no comprometido, una operación completada podría dejar un saldo para el siguiente ciclo, pero solo el resultado neto cobrado puede reinvertirse. El interés compuesto describe crecimiento sobre un saldo que efectivamente aumenta; repetir órdenes no garantiza que ese saldo crezca. Costos, tipo de cambio, demoras y pérdidas también se repiten.",
"<div class='big'>Plataformas P2P y rotación de capital</div><div class='flow'><span data-at='1'>Excedente separado</span><span data-at='2'>Resultado neto cobrado</span><span data-at='2'>Nueva base si es positivo</span></div><div class='concepts'><span data-at='3'>Comisiones</span><span data-at='3'>Variación del precio</span><span data-at='3'>Pérdida posible</span></div>")

set_step(2, 7, 2, "Margen real después de cargos",
"Supongamos una compra de C$1,000 a C$36.70 por dólar y una venta posterior a C$36.95; son precios inventados solo para practicar. La diferencia bruta sería C$6.81. Si transferencias y retiro cuestan C$4, quedan C$2.81 antes de impuestos, tiempo y disputas. Si el precio cambia en contra o el dinero se bloquea, el margen pequeño puede desaparecer.",
"<div class='big'>Margen real después de cargos</div><div class='case-value' data-at='0'>Capital C$1,000</div><div class='formula' data-at='1'>Venta − compra = C$6.81 bruto</div><div class='formula' data-at='2'>C$6.81 − C$4 = C$2.81 netos</div><div class='insight' data-at='3'>Precio ficticio · el margen no es seguro</div>")

set_step(2, 8, 0, "El riesgo sale del presupuesto",
"¡Bienvenido a la clase 8 del módulo 2! Hoy veremos «Riesgos del comercio P2P y cómo protegerte». El dinero de renta, comida, cuotas y emergencia no es capital de operación, aunque una plataforma anuncie un margen atractivo. Una transferencia puede retrasarse, el precio moverse, la cuenta entrar en revisión o una contraparte intentar engañarte. Practicaremos señales de pausa y un protocolo de verificación antes de enviar o liberar fondos.",
"<div class='big'>Riesgos del comercio P2P y cómo protegerte</div><div class='concepts'><span data-at='1'>Renta y comida protegidas</span><span data-at='1'>Reserva separada</span><span data-at='1'>Solo excedente asumible</span></div><div class='flow'><span data-at='2'>Precio</span><span data-at='2'>Pago</span><span data-at='2'>Cuenta</span><span data-at='2'>Contraparte</span></div><div class='insight' data-at='3'>Ante una señal roja: pausa</div>")

set_step(2, 8, 4, "Una caída consume varios ciclos",
"Si la prueba permitida usa C$1,000, una variación adversa de uno por ciento resta C$10 antes de otros cargos. Con C$4 en transferencias, el resultado ilustrativo sería menos C$14. Varias operaciones pequeñas con margen neto de C$2.81 no compensan automáticamente esa pérdida. Define un límite previo, no uses crédito y detén la actividad si la cotización, el pago o la contraparte no coincide con lo acordado.",
"<div class='big'>Una caída consume varios ciclos</div><div class='case-value' data-at='0'>Prueba C$1,000</div><div class='formula' data-at='0'>−1% = −C$10</div><div class='formula' data-at='1'>−C$10 − C$4 = −C$14</div><div class='insight' data-at='3'>Pausa antes de arriesgar más salario</div>")

print("Ejemplos sincronizados: flujo M1L2, regla M1L3 y aplicación P2P M2L6–8.")

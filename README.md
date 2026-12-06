# Aula de Finanzas — versión preparada para despliegue

Esta versión parte del proyecto entregado y conserva su diseño, curso, módulos, sistema de lecciones, exámenes, progreso, certificados, referidos y pagos con Lemon Squeezy. Añade controles de acceso, una muestra comercial pública limitada, CMS para la landing, gestión de usuarios y configuración para Render/Fly.io.

## Reconstrucción integral (diciembre 2026)

Se conserva **toda** la funcionalidad original (registro/login, curso secuencial de 10 módulos × 10 clases con exámenes del 80 %, muestra pública `/muestra`, certificados verificables, referidos con ventana gratuita de 30 días y renovación alumni, pagos y webhooks de Lemon Squeezy, CMS básico, panel de administración) y se añade:

- **Diseño premium** único en toda la plataforma: azul noche profundo, negro azulado, dorado champagne y blanco cálido; tarjetas, botones dorados y tipografía Fraunces/Figtree en landing, login, registro, aula, paneles, certificados y referidos.
- **Panel del estudiante** (`/panel`): progreso real calculado desde la base de datos, resultados e intentos de examen, certificados con descarga, historial de pagos, estado de suscripción y acceso al perfil (`/perfil`: datos y cambio de contraseña).
- **Regla de referidos reforzada en el backend**: el panel solo se habilita con el curso completado al 100 % (certificado final emitido). Sin eso, `/referidos` redirige al curso y las herramientas/imágenes devuelven 403, aunque se escriba la URL manualmente. El menú tampoco muestra «Referidos» antes de completar.
- **Referidos completos**: seguimiento de clics al enlace (con `utm_campaign`), conversiones, historial de comisiones por estado (pendiente/solicitada/pagada/reversada), **solicitudes de retiro** del afiliado eligiendo **PayPal**, **Binance (USDT)** o transferencia (con cuenta destino y red), y pago/rechazo desde administración. Las comisiones solo nacen de pagos reales por webhook; hay protección anti-duplicados, anti-autorreferido y reversión ante reembolsos.
- **Página de compra clara** (`/suscribirse`): el botón principal de la landing lleva a comprar mientras no haya acceso activo y vuelve al aula cuando la suscripción está activa. Botones de **tarjeta/PayPal (Lemon Squeezy)** y **Stripe Checkout (tarjeta de débito/crédito)**; cada uno aparece solo si está configurado.
- **Pagos registrados**: cada pago confirmado por webhook queda en la tabla `payments` (historial del estudiante e ingresos reales del panel). Webhooks con firma HMAC e idempotencia, tanto en Lemon Squeezy (`/webhooks/lemonsqueezy`) como en Stripe (`/webhooks/stripe`: pago, factura, reembolso, cambio de estado y cancelación). Sin credenciales, los pagos siguen deshabilitados (nunca se simulan).
- **Enlaces con el dominio real**: si `APP_URL` quedó sin configurar, los enlaces de referidos y certificados se generan con el dominio de la petición en lugar de `localhost`.
- **Panel administrativo profesional**: métricas reales (registros, suspendidos, ingresos, pagos, comisiones, referidos, certificados, lecciones publicadas), gráficos de 6 meses (registros, pagos, comisiones, certificados), buscador/filtros de estudiantes, **detalle por estudiante**, tabla de afiliados, retiros, **exportación CSV** (usuarios, pagos, comisiones, retiros) y **registro de auditoría**.
- **CMS completo**: además de textos, imagen y color, ahora permite editar **testimonios** (solo reales y autorizados), **preguntas frecuentes**, texto de promoción y precios visibles; secciones adicionales con **arrastrar y soltar, duplicar**, subir/bajar y eliminar; **vista previa del borrador** (`/admin/editor/vista-previa`) e **historial de versiones publicadas** con restauración.
- **Gestión educativa** (`/admin/contenido`): estado real de las 100 clases, edición del contenido de cada lección (JSON validado guardado en BD), publicar/despublicar y restaurar el archivo original.
- **Certificados en PDF**: descarga real generada en el servidor (`/certificado/{alcance}/pdf`), códigos únicos con reintentos y verificación pública con buscador (`/verificar`).
- **Seguridad**: se mantiene scrypt, cookies de sesión, validación de origen/CSRF, límite de intentos de login, cabeceras de seguridad y sanitización de la pizarra; se suma auditoría administrativa y la regla de referidos verificada en servidor.
- **Pruebas**: `tests/test_plataforma.py` (86 comprobaciones) además de `tests/smoke_check.py`.
- **Despliegue**: `.env.example` completo, `render.yaml` con `ADMIN_EMAILS=sergiocanales131294@gmail.com` y todas las variables de pagos/legales/referidos, disco persistente en `/data` (SQLite, una sola instancia).

Pendiente conocido: el contenido de las clases llega como archivos JSON en `app/content/mNN/lNN.json`. Al momento de esta reconstrucción solo está cargada la clase 1-1; las demás se muestran como «Próximamente» hasta que subas sus JSON (o las edites desde `/admin/contenido`). Verifica con `python tools/verificar_contenido.py`.

## Incluido

- Landing comercial pública con acceso visible a **Clase de muestra gratis**.
- `/muestra`: demostración pública limitada a los primeros cuatro pasos de la primera clase. No expone las preguntas del examen ni los demás pasos de esa lección. El aula completa sigue protegida.
- Registro e inicio de sesión; contraseñas con hash scrypt y límite de intentos de autenticación.
- Protección de solicitudes mutables del navegador mediante validación de origen y cookies de sesión seguras en producción.
- Panel de administración: métricas, alumnos, certificados, comisiones y suspensión/reactivación del acceso.
- Roles separados: administrador principal (`ADMIN_EMAILS`) y editor de la landing (`site_editors`).
- Editor CMS: borradores/publicación, textos principales, color, URL o carga optimizada de imagen, y hasta ocho secciones adicionales reordenables.
- Upload de imágenes JPG/PNG/WEBP hasta 5 MB, convertidas a WEBP y almacenadas en el directorio persistente.
- Webhook Lemon Squeezy con verificación HMAC y mejoras al tratamiento del estado de suscripción.
- Endpoint de salud que comprueba también la base de datos.
- `render.yaml` para crear servicio Docker en Render con disco persistente y variables de entorno.
- `fly.toml` conservado con almacenamiento `/data`.
- Scripts de validación del contenido y prueba de humo.

## Requisitos externos que no pueden inventarse

Para activar el servicio real necesitas tu cuenta de Render o Fly.io, el correo que será administrador, la URL final del dominio, los datos de Lemon Squeezy **o** de Stripe y los datos legales/comerciales del titular. Los cobros se mantienen deshabilitados hasta configurar las credenciales de alguno de los dos proveedores. En Stripe: crea un precio mensual (`STRIPE_PRICE_ID`), otro para alumni (`STRIPE_ALUMNI_PRICE_ID`, opcional) y un webhook en `https://TU-DOMINIO/webhooks/stripe` con los eventos `checkout.session.completed`, `invoice.paid`, `charge.refunded`, `customer.subscription.updated` y `customer.subscription.deleted`; su secreto `whsec_...` va en `STRIPE_WEBHOOK_SECRET`. No se ejecutan pagos reales desde las pruebas locales.

**Modelo de precios con Stripe (29 → 10 USD):** el alumno paga 29 USD el primer mes y la suscripción **renueva automáticamente a 10 USD/mes** desde el segundo mes, sin que el alumno haga nada. La app crea un *subscription schedule* de Stripe al confirmarse el pago (fase 1: precio principal hasta el fin del primer periodo; fase 2: precio alumni indefinida). Para activarlo, `STRIPE_ALUMNI_PRICE_ID` debe ser el precio recurrente de **10 USD/mes**; si no está configurado, la suscripción renueva a 29 USD. El mismo precio de 10 USD sirve para la renovación alumni manual de quien completó el curso y cuya suscripción principal ya terminó (la app evita el doble cobro si la suscripción principal sigue activa). Con Lemon Squeezy no hay cambio automático de precio: la renovación alumni de 10 USD se activa manualmente tras completar el curso.

Los documentos de términos y privacidad ya están redactados en el proyecto, pero la aplicación mantiene deshabilitados los pagos hasta que configures `BUSINESS_NAME`, `BUSINESS_COUNTRY`, `BUSINESS_ADDRESS`, `GOVERNING_LAW`, `REFUND_POLICY` y `CONTACT_EMAIL`. Esos datos dependen del titular real y de la jurisdicción; no se inventan. Revisa los textos con un profesional antes de vender.

### Qué necesitas para que aparezca el carrito de compras (botón de pago)

El botón de pago **solo** aparece cuando están completas las variables de **un** proveedor **y** los datos legales. Sin ellas, la página de compra muestra "Los pagos se están habilitando" y ningún estudiante puede pagar. Checklist para Render → Environment (luego redeploy):

1. **Datos legales** (las 6): `CONTACT_EMAIL`, `BUSINESS_NAME`, `BUSINESS_COUNTRY`, `BUSINESS_ADDRESS`, `GOVERNING_LAW`, `REFUND_POLICY`.
2. **Lemon Squeezy** (tarjeta + PayPal): `LEMONSQUEEZY_API_KEY`, `LEMONSQUEEZY_STORE_ID`, `LEMONSQUEEZY_VARIANT_ID` (producto de 29 USD/mes), `LEMONSQUEEZY_WEBHOOK_SECRET` (crea el webhook en Lemon Squeezy → Settings → Webhooks apuntando a `https://TU-DOMINIO/webhooks/lemonsqueezy`). Opcional: `LEMONSQUEEZY_ALUMNI_VARIANT_ID` (producto de 10 USD/mes).
   **O Stripe** (tarjeta): `STRIPE_SECRET_KEY`, `STRIPE_PRICE_ID`, `STRIPE_WEBHOOK_SECRET` (webhook en `https://TU-DOMINIO/webhooks/stripe`). Opcional: `STRIPE_ALUMNI_PRICE_ID`.

Flujo garantizado: el estudiante se registra → va directo a la página de compra → paga en el proveedor → el webhook activa su acceso → recién ahí ve "Mi curso" y "Mi panel" en el menú. Sin pago confirmado, el menú de estudiante no aparece (solo el botón "Completar mi compra").

### Avisos por correo de retiros (SMTP)

Cuando un estudiante solicita un retiro (desde su panel, con saldo ≥ `REFERRAL_MIN_PAYOUT`, por defecto 60 USD), el sistema envía un correo al responsable con nombre, correo, monto, método y cuenta destino para que procese el pago manual. Configura en Render → Environment:

- `SMTP_HOST` (ej. `smtp.gmail.com`), `SMTP_PORT` (587), `SMTP_USER`, `SMTP_PASS` (en Gmail usa una *contraseña de aplicación*), `SMTP_FROM` (opcional, por defecto `SMTP_USER`).
- `OWNER_NOTIFY_EMAIL` (opcional; por defecto el primer correo de `ADMIN_EMAILS`).

Sin SMTP configurado, el aviso queda registrado en la auditoría del panel admin y en los logs del servidor; el retiro del estudiante nunca se bloquea por el correo. El estado del correo se ve en `/admin/panel` → "Estado de pagos y enlaces".

## Ejecutar localmente en Windows

1. Instala Python 3.12.
2. Descomprime el ZIP y abre PowerShell en la carpeta que contiene `app`, `Dockerfile` y `requirements.txt`.
3. Crea el entorno virtual:

   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
4. Copia `.env.example` a `.env`. Genera una clave segura y configúrala en PowerShell (y completa los datos del responsable antes de habilitar pagos):

   ```powershell
   py -c "import secrets; print(secrets.token_urlsafe(48))"
   $env:SECRET_KEY="PEGA_AQUI_LA_CLAVE_GENERADA"
   $env:ADMIN_EMAILS="tu-correo@dominio.com"
   $env:DB_PATH="./aula.db"
   $env:UPLOAD_DIR="./uploads"
   $env:APP_URL="http://127.0.0.1:8000"
   $env:HTTPS_ONLY="0"
   $env:ENVIRONMENT="development"
   $env:DEV_MODE="0"
   ```
5. Inicia la aplicación:

   ```powershell
   uvicorn app.main:app --reload
   ```
6. Abre `http://127.0.0.1:8000`. Regístrate usando el correo configurado en `ADMIN_EMAILS` para obtener el rol administrador.

## Publicar en Render

1. Sube el contenido completo de esta carpeta a la raíz de un repositorio GitHub.
2. En Render elige **New > Blueprint** y conecta el repositorio. Render leerá `render.yaml`.
3. El Blueprint crea un servicio Docker, un disco persistente de 1 GB montado en `/data` y variables base. Solicita un plan pagado porque Render solo permite discos persistentes en servicios pagados.
4. Cuando Render solicite los valores `sync: false`, completa:
   - `ADMIN_EMAILS`: tu correo de administrador.
   - `APP_URL`: URL HTTPS asignada por Render, por ejemplo `https://aula-finanzas.onrender.com` (usa la URL real que aparezca en el Dashboard).
   - Antes de vender, configura `CONTACT_EMAIL`, `BUSINESS_NAME`, `BUSINESS_COUNTRY`, `BUSINESS_ADDRESS`, `GOVERNING_LAW` y `REFUND_POLICY` con los datos reales del titular.
   - Si todavía no activarás cobros, no agregues las variables `LEMONSQUEEZY_*`. Cuando la cuenta esté lista, agrégalas manualmente en Environment.
5. Render genera `SECRET_KEY` automáticamente. No la publiques ni la compartas.
6. Tras el deploy, visita `/healthz`. Debe devolver `status: ok` y `database: ok`.
7. Registra una cuenta con el correo definido en `ADMIN_EMAILS`; inicia sesión y prueba `/admin/panel` y `/admin/editor`.
8. Comprueba `/muestra` desde una ventana privada/sin iniciar sesión.
9. Antes de cobrar, configura el webhook de Lemon Squeezy en `https://TU-DOMINIO/webhooks/lemonsqueezy`, introduce el mismo secreto en Render y prueba eventos en modo test: suscripción creada, renovada, cancelada, expirada y reembolsada.

**Almacenamiento Render:** el filesystem ordinario de Render es efímero. El Blueprint adjunta un disco persistente, que requiere un servicio pagado. Como el proyecto usa SQLite en ese disco, mantén una sola instancia; Render no permite escalar horizontalmente un servicio con disco persistente. Revisa el costo vigente antes de crear los recursos. Consulta la [documentación oficial de discos persistentes](https://render.com/docs/disks) y [servicios web](https://render.com/docs/web-services).

## Publicar en Fly.io

1. Instala Fly CLI e inicia sesión.
2. Cambia `app` en `fly.toml` por un nombre único.
3. Crea la app y el volumen `aula_data` montado en `/data`.
4. Configura secretos (`SECRET_KEY`, `ADMIN_EMAILS`, `APP_URL`, `CONTACT_EMAIL` y las claves de Lemon Squeezy cuando estén listas).
5. Despliega y comprueba `/healthz`.

## Editor visual

Entra como administrador y abre `/admin/editor`:

1. Cambia los textos principales y color.
2. Escribe una URL de imagen o sube una imagen desde tu computadora.
3. Añade hasta ocho secciones extra, edita su contenido y cambia su orden con las flechas.
4. Guarda el borrador y revisa la landing.
5. Pulsa **Publicar cambios** para que se vean públicamente.
6. Para conceder acceso de editor, registra primero a esa persona como usuario y luego agrégala en el apartado de permisos. Un editor no administra pagos ni usuarios.

El editor permite reordenar las secciones adicionales; el orden de las secciones originales del diseño base no se cambia desde el CMS.

## Clases JSON

Se conserva el contenido JSON que venía en el ZIP original. No se fabricaron las otras clases: el propietario indicó que subirá sus 100 JSON al final. Copia cada archivo a `app/content/mNN/lNN.json` y ejecuta:

```powershell
python tools/verificar_contenido.py
```

El verificador muestra faltantes y clases cortas/incompletas. Antes de abrir el curso, el resultado debe reflejar las 100 clases esperadas y el contenido debe revisarse.

## Pruebas locales ejecutadas

```powershell
python tests/smoke_check.py
python tests/test_plataforma.py
```

La primera comprueba creación de tablas, health check, landing, muestra pública limitada, privacidad del aula, validación de origen en POST, registro y acceso al panel CMS. La segunda (86 comprobaciones) verifica además: la regla de referidos al 100 % en backend (sin curso, parcial y 100 % sin certificado denegados; con certificado, permitido), examen real y progreso en el panel, emisión y PDF de certificado, verificación pública, clics y comisiones por pagos reales firmados, idempotencia y firma inválida de webhooks, reversión por reembolso, anti-autorreferido, flujo completo de retiro (PayPal / Binance USDT con red y referencia de pago), compra con Stripe (checkout, webhook firmado, duplicados, reembolso, cancelación y comisión por pago real), métricas/buscador/detalle/exportaciones del admin, CMS con testimonios/FAQ/vista previa/versiones, gestión de contenido, auditoría, perfil y cambio de contraseña, y permisos (un estudiante no entra al admin ni exporta). Ninguna prueba sustituye un deploy real ni una transacción real con Lemon Squeezy: usa el modo de prueba del proveedor antes de vender.

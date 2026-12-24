# 🔒 Revisión de seguridad — Aula de Finanzas

**Repositorio:** `sergiocanales131294-cmyk/aula-de-finanza01` · **Fecha:** 2026-12-24 (actualizado: correcciones aplicadas)
**Alcance:** `app/main.py` (2,500+ líneas), plantillas Jinja, `lesson.js`, esquema SQL, Dockerfile, `render.yaml`, `fly.toml`, workflow de GitHub Actions y dependencias.

---

## 1. Respuesta directa

> *«¿Tiene seguridad completa ante ataques… o si alguien quiere cambiar palabras en la barra [URL] y accede a cosas que no debe?»*

**Sobre manipular la barra de direcciones (URL): está bien protegido.** Lo verifiqué empíricamente con 45+ pruebas adversariales ejecutadas contra la app real (TestClient):

| Intento de ataque por URL | Resultado |
|---|---|
| Abrir `/leccion/5/1` sin haber desbloqueado el módulo | ❌ 303 → `/curso` (o `/suscribirse` sin pago) |
| Abrir `/certificado/final` sin completar el curso | ❌ 303 → `/curso` |
| Escuchar `/api/audio/5/1/…` (contenido de pago) sin acceso | ❌ 403 |
| Hacer examen `/api/examen/5/1` de un módulo bloqueado | ❌ 403 |
| Marcar progreso falso con `/api/posicion` (step:99) | ❌ No desbloquea nada |
| Forzar respuestas del examen desde el cliente | ❌ Corrección 100 % servidor |
| Leer el hilo de soporte de otro usuario (`/soporte/{id}`) | ❌ 404 |
| Ver `/admin/panel`, `/admin/usuario/{id}`, CSV sin ser admin | ❌ 303 o 403 |
| Entrar al CMS `/admin/editor` sin rol | ❌ 303 → `/login` |
| Subir `../../` en `/referidos/imagen/{name}.png` | ❌ 404 |
| Llamar al pipeline de audio `/internal/*` sin token | ❌ 404 (falla cerrado) |
| Falsificar un webhook de Stripe | ❌ 401 (HMAC con `compare_digest`) |
| **Host manipulado en la cabecera `Host`** | ❌ **`public_base()` lo ignora y usa `APP_URL`** *(corregido)* |
| **Evadir/bloquear el rate-limit rotando `X-Forwarded-For`** | ❌ **Se usa la última entrada (la del proxy)** *(corregido)* |

**Sobre «seguridad completa»:** nadie la tiene. En la primera revisión encontré 1 crítico, 4 medios y 9 bajos; **todos los hallazgos aplicables ya fueron corregidos y verificados** (ver §5). No detecté ninguna forma de escalar privilegios, saltarse el pago, robar datos de otros usuarios ni inyectar JavaScript como visitante o estudiante.

---

## 2. Lo que ya está bien hecho ✅

**Autenticación y sesiones**
- Contraseñas con **scrypt** (n=2¹⁴, sal de 16 bytes) + comparación con `hmac.compare_digest`.
- `SECRET_KEY` obligatoria (≥32 chars) — la app no arranca sin ella.
- Cookie de sesión: `httponly`, `samesite=lax`, `secure` con `HTTPS_ONLY=1` (verificado), expiración 14 días.
- **Nuevo:** `session_epoch` — cambiar la contraseña invalida todas las cookies antiguas (incluida una robada), manteniendo viva la sesión actual.
- **Nuevo:** verificación en dos pasos (**2FA/TOTP** RFC 6238, sin dependencias) activable desde el perfil, con recuperación por el administrador.
- Rate-limit de login/registro/2FA: 10 intentos / 15 min por IP real (verificado → 429).
- Bloqueo de `DEV_MODE=1` en producción.

**CSRF (fuerza cruzada)**
- Middleware global: todo POST/PUT/PATCH/DELETE debe traer `Origin`/`Referer` del mismo host → 403. Excepciones autenticadas criptográficamente: webhook Stripe (HMAC) y pipeline interno (bearer).
- Tokens CSRF dedicados en soporte y CMS; cierre de sesión por POST.

**XSS (inyección de JavaScript)**
- Jinja2 con autoescape activado; JSON de lecciones con `|tojson` (escapa `<`/`>`); sanitizador whitelist para el HTML de la pizarra (aplica también a overrides del admin); textos en `lesson.js` con `textContent`; `theme_accent` validado con regex; URLs del CMS restringidas.
- **Nuevo:** cabecera **Content-Security-Policy** (`default-src 'self'`, `frame-ancestors 'none'`, `base-uri 'self'`, `form-action 'self'`, `object-src 'none'`, scripts externos bloqueados) — configurable/desactivable con `CONTENT_SECURITY_POLICY`.

**Autorización / IDOR** — roles verificados en el servidor en cada ruta; datos siempre filtrados por `user_id` (verificado con dos usuarios simultáneos).

**SQL** — prácticamente todo parametrizado; los f-strings usan valores internos fijos.

**Pagos** — webhook con firma v1 + idempotencia por `event_key`; comisiones con tope, sin autorreferido y reversibles. **Nuevo:** transacciones de retiro con `BEGIN IMMEDIATE` (sin carrera).

**Subidas** — re-codificación con Pillow (polglot eliminado), límites de tamaño/píxeles, nombres aleatorios; soporte y audios fuera de directorios públicos con control de pertenencia.

**CI/CD** — permisos mínimos, validación de inputs al shell, sin secretos reales en el repositorio.

---

## 3. Hallazgos de la primera revisión → estado

### 🔴 CRÍTICO — Pillow 11.1.0 con CVEs alcanzables desde las subidas
**✅ APLICADO.** `requirements.txt` → `Pillow==13.0.0` (corrige CVE-2026-112403 JPEG+`thumbnail()` — el camino exacto de la app —, CVE-2026-96639, CVE-2026-112900, CVE-2026-112393 y el `libopenjp2` de GHSA-78g4-xqwv-q3g8) [1](https://www.ox.security/blog/three-critical-pillow-cves-rce-and-heap-overflows-in-pythons-imaging-library-cve-2026-112900-cve-2026-112393-cve-2026-112403/) [3](https://cve.now/packages/pypi/pillow) [4](https://thehackernews.com/2026/10/critical-flaw-in-python-popular-pillow.html). Verificado: `Pillow 13.0.0` instalado y suite completa en verde. *Nota: reconstruir la imagen Docker; si aparece la 13.1.0, subir también (CVE-2026-137940).*

### 🟡 MEDIO — Rate-limit por IP colapsable detrás del proxy
**✅ APLICADO.** `auth_attempt_key()` ahora usa la **última entrada de `X-Forwarded-For`** (la que agrega el proxy; las anteriores las controla el cliente): ni bloqueo global compartiendo la IP del proxy ni evasión rotando la cabecera (verificado con pruebas unitarias). Dockerfile: `--proxy-headers --forwarded-allow-ips='*'` (patrón oficial de Render/Fly; la app solo es accesible a través del proxy).

### 🟡 MEDIO — Host header de confianza total en `public_base()`
**✅ APLICADO.** El `Host` de la petición solo se usa si coincide con `APP_URL` o con un dominio extra de la nueva variable `APP_ALLOWED_HOSTS`. Un Host manipulado ya no puede producir enlaces de Stripe/referidos/certificados hacia un dominio del atacante (verificado). `config_diagnostics()` ahora avisa también si `APP_URL` está vacía.

### 🟡 MEDIO — Sin CSP ni HSTS
**✅ APLICADO.** CSP completo en el middleware (ver §2) + `Strict-Transport-Security: max-age=31536000; includeSubDomains` cuando `HTTPS_ONLY=1` (verificado). Personalizable con `CONTENT_SECURITY_POLICY` (vacío/`off` lo desactiva). *Mejora futura: migrar los scripts inline a nonce/hash para poder quitar `'unsafe-inline'` de `script-src`.*

### 🟡 MEDIO — jinja2 3.1.5 → 3.1.6
**✅ APLICADO.** `jinja2==3.1.6` en `requirements.txt` (cierra CVE-2025-27516) [2](https://cve.now/packages/pypi/jinja2).

### 🟢 BAJOS
1. **CSV con inyección de fórmulas** — **✅ APLICADO:** `_csv_cell()` antepone `'` a celdas que empiezan con `=`, `+`, `-`, `@`, tab o CR (verificado con nombre `=HYPERLINK(...)`).
2. **Enumeración de cuentas en registro** — *pendiente de decisión* (aceptable hoy; cambiarlo rompe el mensaje «correo ya registrado»).
3. **Sesión no invalidada al cambiar contraseña** — **✅ APLICADO:** `session_epoch` + validación en `current_user()` (verificado: cookie con epoch viejo → 303 `/login`).
4. **Sin recuperación de contraseña** — *pendiente de decisión* (implica enviar correos con enlace de un solo uso; SMTP ya está configurable).
5. **Carrera (TOCTOU) en retiros** — **✅ APLICADO:** `BEGIN IMMEDIATE` en solicitud, pago y rechazo de retiros.
6. **Correo personal en `TEST_STUDENT_EMAIL` por defecto** — **✅ APLICADO:** valor por defecto vacío; `render.yaml` ahora declara la variable (`sync: false`) para que se configure en el panel de Render. ⚠️ **Acción del propietario:** definir `TEST_STUDENT_EMAIL` en Render si usa la cuenta de pruebas (y `ADMIN_EMAILS` ya estaba declarado).
7. **Admin sin 2FA** — **✅ APLICADO:** TOTP completo (activar/desactivar en `/perfil`, paso 2 en `/login/2fa`, botón «Quitar 2FA» en la ficha de usuario admin para recuperación, audit_log en cada cambio). Verificado de extremo a extremo.
8. **Registro sin verificación de correo** — *pendiente de decisión* (requiere envío de correos de verificación).
9. **`X-Forwarded-Proto` leído del cliente** — **✅ APLICADO de forma indirecta:** con `--forwarded-allow-ips` el esquema lo valida uvicorn solo cuando el peer es el proxy de confianza, y el Host ya debe ser el propio.

---

## 4. Corrección de texto solicitada: «instructor virtual» → «animación virtual»

**✅ APLICADO en todas las ocurrencias (9):** FAQ de `DEFAULT_FAQS` (`app/main.py`), `home.html` (×5), `leccion.html` (alt), `_avatar.html` (aria-label) y el prompt de `tools/generar_contenido.py`, con concordancia de género corregida («**una** animación virtual»).

**Migración automática en la BD** (`_migrate_wording()` al arranque, idempotente): reemplaza la frase en `site_content` (borrador + publicado — las FAQ en vivo se guardan en la base, no en el código) y en `lesson_overrides`. Verificado: una FAQ con el texto viejo insertada en la BD se sirve corregida tras el arranque.

*Quedan sin tocar (por no ser la frase exacta solicitada): las etiquetas visibles «Instructor de Aula de Finanzas» y `aria-label="Instructor de la clase"` en `leccion.html`. Si también quieres cambiarlas, se hacen en un minuto.*

---

## 5. Verificación final (tras las correcciones)

- **Suite del repositorio:** `verificar_lecciones` + `smoke_check` + `verify_flujos` + `verify_diagnostico` + `verify_alumni` + `verify_stripe_renovacion` → **6/6 PASS**.
  - `verify_diagnostico` y `smoke_check` se ajustaron para asertar el *nuevo* comportamiento (Host ajeno ignorado; `TEST_STUDENT_EMAIL` por variable de entorno).
- **Sondeo de correcciones (nuevo):** **37/37 PASS** — redacción + migración de BD, CSP/HSTS, allowlist de Host, clave de rate-limit por XFF, CSV anti-fórmula, epoch de sesión, 2FA completo (activar → login → código falso rechazado → código correcto → desactivar → quitar por admin), `TEST_STUDENT_EMAIL` vacío, rate-limit 429, healthz.
- **Regresión de la primera revisión:** CSRF, IDOR de soporte/admin, gating de módulos, webhook 401, pipeline 404, `/dev/*` ausente, logout solo-POST, cabeceras → **todo PASS**.

## 6. Estado final del plan de acción

| # | Acción | Estado |
|---|---|---|
| 1 | Pillow ≥13.0.0 + jinja2 3.1.6 | ✅ Hecho (reconstruir Docker) |
| 2 | HSTS + CSP | ✅ Hecho |
| 3 | Validar `Host` contra `APP_URL` | ✅ Hecho |
| 4 | IP real detrás del proxy para el rate-limit | ✅ Hecho |
| 5 | Endurecimientos bajos (CSV, sesión, transacciones, correo por defecto, 2FA) | ✅ Hecho (4 pendientes de *decisión*, ver §3) |

**Pendientes que requieren tu decisión** (no son fallos, son productos/políticas): verificación de correo en registro, recuperación de contraseña por email, mensaje de «correo ya registrado», y —si quieres— renombrar también las etiquetas «Instructor …» restantes. Recuerdo también **definir `TEST_STUDENT_EMAIL` en Render** y **reconstruir la imagen Docker** para que Pillow 13.0.0 quede en producción.

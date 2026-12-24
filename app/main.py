"""Aula de Finanzas: registro, pago por suscripcion, curso por niveles con examen,
certificado verificable, programa de referidos con ventana de 30 dias, estado alumni
(renovacion $10/mes) y panel de administracion."""
import base64, csv, hashlib, hmac, io, json, os, random, secrets, sqlite3, struct, sys, re, time
# Import robusto: funciona tanto si se lanza como `uvicorn app.main:app`
# (desde la raíz del proyecto) como `uvicorn main:app` (desde app/).
try:
    from app.db import get_db, init_db
except ImportError:
    from db import get_db, init_db
# from contextlib import closing  # ya no se usa, reemplazado por get_db()
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlsplit
from html import escape
from html.parser import HTMLParser

import httpx
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # Pillow es obligatoria ahora, pero evitamos romper el arranque
    Image = ImageDraw = ImageFont = None

BASE = Path(__file__).parent
DB = os.getenv("DB_PATH", "aula.db")
APP_URL = os.getenv("APP_URL", "http://localhost:8000")
# Stripe: tarjeta vía Checkout. Solo se activa si están las tres variables;
# sin ellas no aparece ningún botón de pago.
STRIPE_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_PRICE = os.getenv("STRIPE_PRICE_ID", "")
STRIPE_ALUMNI_PRICE = os.getenv("STRIPE_ALUMNI_PRICE_ID", "")
STRIPE_HOOK = os.getenv("STRIPE_WEBHOOK_SECRET", "")
STRIPE_READY = all((STRIPE_KEY, STRIPE_PRICE, STRIPE_HOOK))
PRICE = os.getenv("PRICE_LABEL", "29 USD / mes")
ALUMNI_PRICE = os.getenv("ALUMNI_PRICE_LABEL", "10 USD / mes")
DEV = os.getenv("DEV_MODE") == "1"
if DEV and os.getenv("ENVIRONMENT", "production").lower() == "production":
    raise RuntimeError("DEV_MODE=1 no está permitido en producción")
REF_FIXED = float(os.getenv("REFERRAL_FIXED", "20"))        # comision fija en USD por pago (0 = usar porcentaje)
REF_PCT = float(os.getenv("REFERRAL_PCT", "69"))            # solo si REFERRAL_FIXED=0
REF_MONTHS = int(os.getenv("REFERRAL_MONTHS", "1"))         # cuantos pagos de cada referido generan comision
REF_MIN = os.getenv("REFERRAL_MIN_PAYOUT", "60")            # saldo minimo para retirar (USD)
REF_WINDOW_DAYS = int(os.getenv("REFERRAL_WINDOW_DAYS", "30"))  # dias gratis para referir tras completar el curso
CONTACT = os.getenv("CONTACT_EMAIL", "")
# Único correo elegible para una cuenta de pruebas de estudiante; el acceso
# se concede manualmente desde administración después de que la persona se registre.
# Vacío por defecto: cada despliegue lo define en su variable de entorno.
TEST_STUDENT_EMAIL = (os.getenv("TEST_STUDENT_EMAIL") or "").strip().lower()
BUSINESS_NAME = os.getenv("BUSINESS_NAME", "")
BUSINESS_COUNTRY = os.getenv("BUSINESS_COUNTRY", "")
BUSINESS_ADDRESS = os.getenv("BUSINESS_ADDRESS", "")
GOVERNING_LAW = os.getenv("GOVERNING_LAW", "")
REFUND_POLICY = os.getenv("REFUND_POLICY", "")
LEGAL_READY = all((CONTACT, BUSINESS_NAME, BUSINESS_COUNTRY, BUSINESS_ADDRESS, GOVERNING_LAW, REFUND_POLICY))
ADMINS = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()}
# Cabecera CSP: bloquea la carga de scripts/estilos desde dominios ajenos y el
# clickjacking. Se puede personalizar con CONTENT_SECURITY_POLICY o desactivar
# con CONTENT_SECURITY_POLICY=off (los inline scripts actuales requieren
# 'unsafe-inline'; pasar a nonce/hash es una mejora futura).
CSP_VALUE = os.getenv("CONTENT_SECURITY_POLICY",
    "default-src 'self'; script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; "
    "img-src 'self' data: https:; media-src 'self' https:; "
    "connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; "
    "form-action 'self'; object-src 'none'").strip()
# Notificaciones por correo al responsable (retiros de comisiones, avisos).
# SMTP opcional: sin estas variables el aviso queda en audit_log y stdout,
# nunca rompe el flujo del estudiante.
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587") or 587)
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")
SMTP_FROM = os.getenv("SMTP_FROM", "") or SMTP_USER
OWNER_NOTIFY = os.getenv("OWNER_NOTIFY_EMAIL", "") or (sorted(ADMINS)[0] if ADMINS else "")
MAIL_READY = bool(SMTP_HOST and SMTP_USER and SMTP_PASS and OWNER_NOTIFY)
PASS_RATIO, EXAM_SIZE, LESSONS_PER_MODULE = 0.8, 6, 10
FONTS = BASE / "static" / "fonts"
ADS = BASE / "static" / "ads"
MEDIA_DIR = Path(os.getenv("UPLOAD_DIR", str(BASE / "uploads"))).resolve()
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
# Capturas de soporte fuera del directorio /media público; se sirven solo tras
# comprobar que quien solicita el archivo pertenece al hilo o es administrador.
SUPPORT_DIR = Path(os.getenv("SUPPORT_UPLOAD_DIR", str(BASE / "support_private"))).resolve()
if SUPPORT_DIR == MEDIA_DIR or MEDIA_DIR in SUPPORT_DIR.parents:
    raise RuntimeError("SUPPORT_UPLOAD_DIR debe estar fuera del directorio público /media")
SUPPORT_DIR.mkdir(parents=True, exist_ok=True)
# Audios privados del curso: nunca se montan como archivos estáticos públicos.
# En Render se ubican en el disco persistente /data.
LESSON_AUDIO_DIR = Path(os.getenv("LESSON_AUDIO_DIR", "/tmp/aula-lesson-audio")).resolve()
if LESSON_AUDIO_DIR == MEDIA_DIR or MEDIA_DIR in LESSON_AUDIO_DIR.parents:
    raise RuntimeError("LESSON_AUDIO_DIR debe estar fuera del directorio público /media")
LESSON_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
LESSON_AUDIO_MAX_BYTES = 20 * 1024 * 1024
AUDIO_PIPELINE_TOKEN = os.getenv("AUDIO_PIPELINE_TOKEN", "")
GITHUB_TTS_DISPATCH_TOKEN = os.getenv("GITHUB_TTS_DISPATCH_TOKEN", "")
GITHUB_TTS_REPOSITORY = os.getenv("GITHUB_TTS_REPOSITORY", "sergiocanales131294-cmyk/aula-de-finanza01")

# Lifespan: inicializa DB y ejecuta migraciones al arranque.
# Garantiza que las tablas existan en el primer deploy del volumen vacío.
from contextlib import asynccontextmanager

@asynccontextmanager
async def _lifespan(_app: FastAPI):
    _migrate_columns()    # agrega columnas nuevas a users si faltan (DBs viejas)
    init_db()              # crea tablas y indices que falten (idempotente)
    _migrate_support_threads()  # permite varios asuntos/hilos por estudiante
    _migrate_wording()     # "instructor virtual" -> "animación virtual" en contenido guardado
    yield

SECRET_KEY = os.getenv("SECRET_KEY", "")
if len(SECRET_KEY) < 32:
    raise RuntimeError("SECRET_KEY debe estar configurada y tener al menos 32 caracteres aleatorios")

app = FastAPI(title="Aula de Finanzas", lifespan=_lifespan)
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY, same_site="lax",
                   https_only=os.getenv("HTTPS_ONLY", "1") == "1", max_age=60 * 60 * 24 * 14)

@app.middleware("http")
async def security_headers_and_csrf(request: Request, call_next):
    # Los POST del navegador deben proceder del mismo origen. Stripe llama
    # al webhook servidor-a-servidor y se valida con su firma HMAC.
    if (request.method in {"POST", "PUT", "PATCH", "DELETE"}
            and request.url.path != "/webhooks/stripe"
            and not request.url.path.startswith("/internal/audio-pipeline/")):
        source = request.headers.get("origin") or request.headers.get("referer")
        if not source or urlsplit(source).netloc.lower() != request.headers.get("host", "").lower():
            return JSONResponse({"detail": "Solicitud de origen no permitido"}, status_code=403)
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    if CSP_VALUE and CSP_VALUE.lower() != "off":
        response.headers.setdefault("Content-Security-Policy", CSP_VALUE)
    if os.getenv("HTTPS_ONLY", "1") == "1":
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return response
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
app.mount("/media", StaticFiles(directory=MEDIA_DIR), name="media")
tpl = Jinja2Templates(directory=BASE / "templates")
CURSO = json.loads((BASE / "content" / "curso.json").read_text("utf-8"))["modules"]


# ---------- base de datos ----------
def db():
    """Compat: devuelve una conexión suelta (sin auto-commit/cerrar).
    Preferido: usar `with get_db() as c:` desde el código nuevo."""
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

# Migraciones de columnas (idempotentes). Se ejecutan en lifespan al arranque.
_MIGRATION_COLS = ("ref_code TEXT", "referred_by TEXT", "course_completed_at TEXT",
                   "alumni_until TEXT", "ref_window_until TEXT", "admin_suspended INTEGER NOT NULL DEFAULT 0",
                   "alumni_sub_id TEXT", "test_access INTEGER NOT NULL DEFAULT 0",
                   "totp_secret TEXT", "totp_enabled INTEGER NOT NULL DEFAULT 0",
                   "session_epoch INTEGER NOT NULL DEFAULT 0")
_MIGRATION_COMMISSION_COLS = ("paid_at TEXT", "updated_at TEXT")
_MIGRATION_PAYOUT_COLS = ("account TEXT", "network TEXT")

def _migrate_columns():
    """Agrega columnas nuevas a las tablas si no existen (idempotente).
    Solo corre el ALTER TABLE; el índice lo crea init_db() al final."""
    try:
        with get_db() as c:
            for col in _MIGRATION_COLS:
                try:
                    c.execute(f"ALTER TABLE users ADD COLUMN {col}")
                except sqlite3.OperationalError:
                    pass
            for col in _MIGRATION_COMMISSION_COLS:
                try:
                    c.execute(f"ALTER TABLE commissions ADD COLUMN {col}")
                except sqlite3.OperationalError:
                    pass
            for col in _MIGRATION_PAYOUT_COLS:
                try:
                    c.execute(f"ALTER TABLE payout_requests ADD COLUMN {col}")
                except sqlite3.OperationalError:
                    pass
    except sqlite3.OperationalError:
        # La tabla users todavía no existe (DB recién creada): init_db la creará
        # con todas las columnas incluidas.
        pass

def _migrate_support_threads():
    """Quita el UNIQUE por usuario de la versión inicial de soporte, preservando hilos y mensajes."""
    with get_db() as c:
        indexes = c.execute("PRAGMA index_list('support_threads')").fetchall()
        unique_user = False
        for idx in indexes:
            if idx["unique"]:
                cols = c.execute(f"PRAGMA index_info('{idx['name']}')").fetchall()
                if [col["name"] for col in cols] == ["user_id"]:
                    unique_user = True
                    break
        if not unique_user:
            return
        c.execute("BEGIN IMMEDIATE")
        c.execute("ALTER TABLE support_threads RENAME TO support_threads_legacy")
        c.execute("""CREATE TABLE support_threads (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'abierto',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )""")
        c.execute("""INSERT INTO support_threads(id,user_id,subject,status,created_at,updated_at)
                     SELECT id,user_id,subject,status,created_at,updated_at FROM support_threads_legacy""")
        c.execute("DROP TABLE support_threads_legacy")
        c.execute("CREATE INDEX IF NOT EXISTS idx_support_threads_updated ON support_threads(updated_at)")

_WORDING_FIXES = (
    ("un instructor virtual", "una animación virtual"),
    ("Un instructor virtual", "Una animación virtual"),
    ("instructor virtual", "animación virtual"),
    ("Instructor virtual", "Animación virtual"),
)

def _migrate_wording():
    """Reemplaza 'instructor virtual' por 'animación virtual' en el contenido
    guardado en la base de datos (FAQ del CMS y lecciones con override).
    Idempotente: si la frase ya no existe, no hace nada."""
    def fix(text):
        for old, new in _WORDING_FIXES:
            text = text.replace(old, new)
        return text
    try:
        with get_db() as c:
            row = c.execute("SELECT draft_json,published_json FROM site_content WHERE id=1").fetchone()
            if row:
                draft, published = row["draft_json"] or "", row["published_json"] or ""
                fixed_draft, fixed_published = fix(draft), fix(published)
                if (fixed_draft, fixed_published) != (draft, published):
                    c.execute("UPDATE site_content SET draft_json=?, published_json=? WHERE id=1",
                              (fixed_draft, fixed_published))
            overrides = c.execute("""SELECT key,data_json FROM lesson_overrides
                                     WHERE data_json LIKE '%instructor virtual%'
                                        OR data_json LIKE '%Instructor virtual%'""").fetchall()
            for ov in overrides:
                c.execute("UPDATE lesson_overrides SET data_json=? WHERE key=?",
                          (fix(ov["data_json"]), ov["key"]))
    except sqlite3.OperationalError:
        pass  # tablas aún inexistentes en el primer arranque

def public_base(request=None):
    """URL pública base para enlaces (referidos, certificados, retornos de pago).

    Seguridad contra host-header poisoning: el Host de la petición solo se usa
    si coincide con APP_URL (o con un dominio extra de APP_ALLOWED_HOSTS,
    separados por coma). Si alguien envía un Host manipulado, los enlaces de
    pago/referidos se construyen con APP_URL en lugar del dominio del atacante.
    APP_URL se usa además como respaldo cuando no hay petición (correos)."""
    cfg = (APP_URL or "").strip().rstrip("/")
    if request is not None:
        host = (request.headers.get("host") or "").strip().lower()
        if host and "localhost" not in host and "127.0.0.1" not in host:
            allowed = set()
            if cfg:
                allowed.add(urlsplit(cfg).netloc.lower())
            allowed |= {h.strip().lower() for h in os.getenv("APP_ALLOWED_HOSTS", "").split(",") if h.strip()}
            if host in allowed:
                scheme = request.headers.get("x-forwarded-proto") or request.url.scheme
                return f"{scheme}://{host}"
            # Host no reconocido: se ignora (no se construyen enlaces a dominios ajenos).
    return cfg or "http://localhost:8000"

def config_diagnostics(request=None):
    """Diagnóstico de la configuración de pagos para el administrador.

    Devuelve una lista de (ok, texto) indicando exactamente qué falta o está
    mal configurado, para que el botón de compra no desaparezca sin explicar
    por qué. No incluye valores secretos."""
    items = []
    missing_legal = [n for n, v in (("CONTACT_EMAIL", CONTACT), ("BUSINESS_NAME", BUSINESS_NAME),
                                    ("BUSINESS_COUNTRY", BUSINESS_COUNTRY), ("BUSINESS_ADDRESS", BUSINESS_ADDRESS),
                                    ("GOVERNING_LAW", GOVERNING_LAW), ("REFUND_POLICY", REFUND_POLICY)) if not v]
    items.append((not missing_legal, "Datos legales/comerciales" +
                  ("" if not missing_legal else f": faltan {', '.join(missing_legal)}")))
    missing_stripe = [n for n, v in (("STRIPE_SECRET_KEY", STRIPE_KEY), ("STRIPE_PRICE_ID", STRIPE_PRICE),
                                     ("STRIPE_WEBHOOK_SECRET", STRIPE_HOOK)) if not v]
    items.append((not missing_stripe, "Stripe (tarjeta)" +
                  ("" if not missing_stripe else f": faltan {', '.join(missing_stripe)}")))
    for name, val in (("STRIPE_PRICE_ID", STRIPE_PRICE), ("STRIPE_ALUMNI_PRICE_ID", STRIPE_ALUMNI_PRICE)):
        if val and not val.startswith("price_"):
            items.append((False, f"{name} no parece un ID de precio válido (debe empezar con price_): '{val}'"))
    items.append((bool(STRIPE_ALUMNI_PRICE), "Renovación automática 29 → 10 USD" +
                  ("" if STRIPE_ALUMNI_PRICE else ": falta STRIPE_ALUMNI_PRICE_ID (precio de 10 USD/mes)")))
    items.append((MAIL_READY, "Avisos por correo de retiros (SMTP)" +
                  ("" if MAIL_READY else f": SMTP sin configurar; los avisos van a {OWNER_NOTIFY or 'ningún correo'}")))
    if request is not None:
        host = request.headers.get("host", "")
        cfg = (APP_URL or "").strip()
        if cfg and host and "localhost" not in cfg and "127.0.0.1" not in cfg and host not in cfg:
            items.append((False, f"APP_URL ({cfg}) no coincide con el dominio actual ({host}): "
                                  "corrígela en Render para que los enlaces salgan bien"))
    if not (APP_URL or "").strip():
        items.append((False, "APP_URL vacía: los enlaces de pago, referidos y certificados "
                             "se construirán con http://localhost:8000"))
    return items

def now(): return datetime.now(timezone.utc).isoformat(timespec="seconds")

def parse_dt(s):
    if not s: return None
    dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
    if dt.tzinfo is None:  # fechas sin zona horaria se interpretan como UTC
        dt = dt.replace(tzinfo=timezone.utc)
    return dt

def remember_ref(request):
    code = (request.query_params.get("ref") or "").strip().upper()[:20]
    if code.replace("_", "").isalnum(): request.session["ref"] = code

def asset_v():
    return int(max(f.stat().st_mtime for f in (BASE / "static").iterdir() if f.is_file()))

def auth_attempt_key(request):
    """Clave de rate-limit por IP real del cliente.

    Detrás del proxy de la plataforma, la última entrada de X-Forwarded-For es
    la que agregó el proxy (las anteriores las controla el cliente): usarla
    evita tanto el bloqueo global (todos compartiendo la IP del proxy) como la
    evasión rotando la cabecera. Sin cabecera, se usa la conexión directa."""
    xff = (request.headers.get("x-forwarded-for") or "").strip()
    ip = xff.split(",")[-1].strip() if xff else (request.client.host if request.client else "unknown")
    return hashlib.sha256(ip.encode("utf-8", "ignore")).hexdigest()

def auth_is_limited(request, record=False):
    key = auth_attempt_key(request)
    cutoff = (datetime.now(timezone.utc) - timedelta(minutes=15)).isoformat(timespec="seconds")
    with get_db() as c:
        c.execute("DELETE FROM auth_attempts WHERE attempted_at < ?", (cutoff,))
        count = c.execute("SELECT COUNT(*) FROM auth_attempts WHERE ip_hash=? AND attempted_at>=?", (key, cutoff)).fetchone()[0]
        if record:
            c.execute("INSERT INTO auth_attempts(ip_hash,attempted_at) VALUES(?,?)", (key, now()))
        return count >= 10

def hash_pw(pw, salt=None):
    salt = salt or secrets.token_bytes(16)
    return salt.hex() + "$" + hashlib.scrypt(pw.encode(), salt=salt, n=2**14, r=8, p=1).hex()

def check_pw(pw, stored):
    try:
        salt, _ = stored.split("$")
        return hmac.compare_digest(hash_pw(pw, bytes.fromhex(salt)), stored)
    except (ValueError, TypeError, AttributeError):
        return False

# ---------- segundo factor (TOTP RFC 6238, sin dependencias extra) ----------
def totp_new_secret():
    """Secreto base32 de 160 bits para Google Authenticator / Authy / etc."""
    return base64.b32encode(secrets.token_bytes(20)).decode("ascii")

def totp_code(secret, at=None):
    key = base64.b32decode(secret + "=" * (-len(secret) % 8), casefold=True)
    counter = int((time.time() if at is None else at) // 30)
    digest = hmac.new(key, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    number = (struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF) % 1_000_000
    return f"{number:06d}"

def totp_verify(secret, code):
    """Acepta el código vigente y los de ±1 ventana (30 s) por desfase de reloj."""
    code = (code or "").strip()
    if not secret or not re.fullmatch(r"\d{6}", code):
        return False
    now = time.time()
    return any(hmac.compare_digest(totp_code(secret, now + 30 * k), code) for k in (-1, 0, 1))

def current_user(request):
    uid = request.session.get("uid")
    if not uid: return None
    with get_db() as c:
        u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u:
        return None
    # Sesión invalidada si la contraseña cambió desde otro dispositivo:
    # session_epoch invalida todas las cookies antiguas de golpe.
    epoch = u["session_epoch"] if "session_epoch" in u.keys() else 0
    if int(request.session.get("epoch", 0) or 0) != int(epoch or 0):
        request.session.clear()
        return None
    return u

def is_admin(u): return bool(u) and u["email"] in ADMINS

def is_test_student(u):
    return bool(u) and bool(TEST_STUDENT_EMAIL) and (u["email"] or "").strip().lower() == TEST_STUDENT_EMAIL and bool(u["test_access"])

def can_open(u, done, m, l): return is_admin(u) or is_test_student(u) or lesson_open(done, m, l)

def done_keys(uid):
    with get_db() as c:
        return {r["key"] for r in c.execute("SELECT key FROM progress WHERE user_id=?", (uid,))}

class _BoardSanitizer(HTMLParser):
    """Whitelist mínima para HTML de pizarra dentro de los JSON de lecciones."""
    ALLOWED = {"div", "span"}
    CLASSES = {"big", "coins", "bars", "formula", "flow", "concepts", "case-branches", "case-value", "case-rule", "allocation", "insight"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag not in self.ALLOWED: return
        clean = []
        for key, value in attrs:
            if key == "class" and value in self.CLASSES:
                clean.append(f'class="{escape(value, quote=True)}"')
            elif key == "data-at" and value and re.fullmatch(r"\d{1,2}", value):
                clean.append(f'data-at="{value}"')
            elif key == "style" and tag == "div":
                rules = []
                for rule in (value or "").split(";"):
                    if ":" not in rule: continue
                    prop, val = [x.strip().lower() for x in rule.split(":", 1)]
                    if prop == "width" and re.fullmatch(r"(?:100|[0-9]{1,2})(?:\.[0-9]+)?%", val):
                        rules.append(f"width:{val}")
                    elif prop == "background" and re.fullmatch(r"#[0-9a-f]{3}(?:[0-9a-f]{3})?", val):
                        rules.append(f"background:{val}")
                if rules: clean.append(f'style="{escape(";".join(rules), quote=True)}"')
        self.parts.append("<" + tag + (" " + " ".join(clean) if clean else "") + ">")
    def handle_endtag(self, tag):
        if tag in self.ALLOWED: self.parts.append(f"</{tag}>")
    def handle_data(self, data): self.parts.append(escape(data))

def sanitize_board(value):
    parser = _BoardSanitizer()
    parser.feed(str(value or ""))
    parser.close()
    return "".join(parser.parts)

def _prepare_lesson(data, official_title=None):
    if not isinstance(data, dict) or not isinstance(data.get("steps"), list): return None
    if official_title and data["steps"] and isinstance(data["steps"][0], dict):
        first = data["steps"][0]
        board = str(first.get("board", ""))
        heading = r"""<div[^>]*class=['"][^'"]*big[^'"]*['"][^>]*>.*?</div>"""
        board, count = re.subn(heading, f'<div class="big">{escape(official_title)}</div>',
                               board, count=1, flags=re.IGNORECASE | re.DOTALL)
        if not count:
            board = f"<div class='big'>{escape(official_title)}</div>" + board
        first["board"] = board
        data["title"] = official_title
    spoken_title = re.sub(r"\s*\(integrador\)\s*$", "", official_title or "", flags=re.IGNORECASE)
    for step in data["steps"]:
        if isinstance(step, dict):
            say = str(step.get("say", ""))
            if spoken_title and spoken_title != official_title:
                say = re.sub(re.escape(official_title), lambda match: spoken_title[0].lower() + spoken_title[1:]
                             if match.group(0)[:1].islower() else spoken_title, say, flags=re.IGNORECASE)
            step["say"] = say
            step["board"] = sanitize_board(step.get("board", ""))
    video = str(data.get("video_url", ""))
    data["video_url"] = video if video.startswith("https://") else ""
    return data

def lesson_data(m, l):
    if not (1 <= int(m) <= len(CURSO) and 1 <= int(l) <= LESSONS_PER_MODULE):
        return None
    official_title = CURSO[int(m) - 1]["lessons"][int(l) - 1]
    # Contenido gestionado desde /admin/contenido: si hay override, manda él.
    # published=0 despublica la lección; data_json reemplaza el archivo JSON.
    try:
        with get_db() as c:
            ov = c.execute("SELECT data_json,published FROM lesson_overrides WHERE key=?",
                           (f"{int(m)}-{int(l)}",)).fetchone()
        if ov:
            if not ov["published"]: return None
            if ov["data_json"]:
                try:
                    return _prepare_lesson(json.loads(ov["data_json"]), official_title=official_title)
                except json.JSONDecodeError:
                    return None
    except sqlite3.OperationalError:
        pass
    p = BASE / "content" / f"m{m:02d}" / f"l{l:02d}.json"
    if not p.exists(): return None
    try:
        return _prepare_lesson(json.loads(p.read_text("utf-8")), official_title=official_title)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None

def module_done(done, m): return all(f"{m}-{i}" in done for i in range(1, LESSONS_PER_MODULE + 1))
def module_open(done, m): return m == 1 or module_done(done, m - 1)
def lesson_open(done, m, l): return module_open(done, m) and (l == 1 or f"{m}-{l-1}" in done)

def course_complete(u):
    """Completo cuando se genero el certificado final (course_completed_at)."""
    return bool(u) and bool(u["course_completed_at"])

def window_active(u):
    t = parse_dt(u["ref_window_until"]) if u else None
    return bool(t) and t > datetime.now(timezone.utc)

def alumni_active(u):
    t = parse_dt(u["alumni_until"]) if u else None
    return bool(t) and t > datetime.now(timezone.utc)

def is_active(u):
    if is_admin(u): return True
    if not u or u["admin_suspended"]: return False
    if is_test_student(u): return True
    if alumni_active(u): return True
    if u["sub_status"] in ("active", "on_trial"): return True
    if u["sub_status"] == "cancelled" and u["ends_at"]:
        t = parse_dt(u["ends_at"])
        if t and t > datetime.now(timezone.utc): return True
    # ventana gratuita de 30 dias tras completar el curso: acceso de repaso
    if course_complete(u) and window_active(u): return True
    return False

def ref_eligible(u):
    """Acceso al menú de referidos: excluye cuentas de prueba de estudiante."""
    if is_admin(u): return True
    if not u or is_test_student(u) or not course_complete(u): return False
    return window_active(u) or alumni_active(u) or is_active(u)

def ref_window_state(u):
    """Devuelve ('active'|'expired'|'none', deadline_iso)."""
    t = parse_dt(u["ref_window_until"]) if u and u["ref_window_until"] else None
    if not t: return "none", None
    return ("active" if t > datetime.now(timezone.utc) else "expired"), t.isoformat()

def make_ref_code(uid): return f"AUFN_{uid:05d}"

def ensure_ref_code(u):
    """Activa el codigo de referido de un alumno que completo el curso (idempotente)."""
    if not u or u["ref_code"]: return u["ref_code"]
    code = make_ref_code(u["id"])
    with get_db() as c:
        c.execute("UPDATE users SET ref_code=? WHERE id=? AND ref_code IS NULL", (code, u["id"]))
        c.commit()
    return code

DEFAULT_FAQS = [
    {"q": "¿Necesito conocimientos previos?", "a": "No. El módulo 1 parte desde cero y cada módulo construye sobre el anterior."},
    {"q": "¿Cuánto tiempo necesito?", "a": "Cada clase dura unos 15 minutos más el examen. Vas a tu ritmo y tu avance se guarda."},
    {"q": "¿En qué se diferencia de ver videos sueltos?", "a": "En la secuencia, la evaluación y la práctica: cada tema se apoya en el anterior, se comprueba con un examen y termina en un entregable aplicable."},
    {"q": "¿Qué pasa si no apruebo un examen?", "a": "Repites la clase y haces el examen otra vez con preguntas distintas. No hay límite de intentos."},
    {"q": "¿Sirve en mi país?", "a": "Los principios son universales. En los temas legales y fiscales cada clase indica qué verificar según tu país, porque las normas cambian."},
    {"q": "¿Las clases las da una persona?", "a": "Las imparte una animación virtual. El contenido se elabora con apoyo de herramientas digitales, incluida la inteligencia artificial, y puede contener errores: por eso es educativo y debes verificar tu caso con un profesional."},
    {"q": "¿Los certificados tienen validez oficial?", "a": "No. Acreditan que completaste el curso y se verifican con un código, pero no son un título."},
    {"q": "¿Me garantizan ganancias?", "a": "No. Es un curso educativo. Los resultados dependen de tus decisiones y de tu situación."},
    {"q": "¿Cuánto dura mi acceso?", "a": "Tu acceso se activa al confirmar el pago y se mantiene activo mientras la suscripción esté vigente. La renovación es mensual."},
]

DEFAULT_SITE_CONTENT = {
    "hero_title": "Aprende a gestionar tu dinero con criterio y estructura",
    "hero_subtitle": "Un programa práctico de educación financiera, paso a paso y a tu ritmo.",
    "hero_cta": "Adquirir el curso",
    "announcement": "Formación financiera práctica, desde las bases hasta la planificación patrimonial.",
    "about_title": "Aprende a tomar mejores decisiones financieras",
    "about_text": "Estudia con una ruta organizada, ejercicios y evaluaciones para comprobar lo aprendido.",
    "image_url": "",
    "theme_accent": "#c69b45",
    "custom_sections": [],
    "testimonials": [],
    "faqs": list(DEFAULT_FAQS),
    "promo_text": "",
    "price_label": "",
    "alumni_price_label": "",
}

def site_content(published=True):
    try:
        with get_db() as c:
            row = c.execute("SELECT draft_json,published_json FROM site_content WHERE id=1").fetchone()
        if row:
            data = json.loads(row["published_json"] if published else row["draft_json"])
            merged = dict(DEFAULT_SITE_CONTENT)
            if isinstance(data, dict):
                merged.update(data)
            return merged
    except (sqlite3.OperationalError, ValueError, TypeError):
        pass
    return {**DEFAULT_SITE_CONTENT, "faqs": list(DEFAULT_FAQS), "custom_sections": [], "testimonials": []}

def audit(admin_email, action, target="", detail=""):
    try:
        with get_db() as c:
            c.execute("INSERT INTO audit_log(admin_email,action,target,detail,at) VALUES(?,?,?,?,?)",
                      (admin_email or "", action, str(target), str(detail)[:500], now()))
    except sqlite3.OperationalError:
        pass

def send_owner_email(subject, body):
    """Avisa al responsable por correo (retiros de comisiones, etc.).

    Nunca lanza excepciones: si el SMTP no está configurado o falla, deja
    constancia en audit_log y en stdout para que el aviso no se pierda.
    Devuelve True solo si el correo se envió de verdad."""
    if not OWNER_NOTIFY:
        return False
    if not MAIL_READY:
        audit("sistema", "aviso_sin_smtp", OWNER_NOTIFY, f"{subject} | {body[:240]}")
        print(f"[aviso-sin-smtp] Para: {OWNER_NOTIFY} | Asunto: {subject}\n{body[:600]}", flush=True)
        return False
    import smtplib
    from email.message import EmailMessage
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = SMTP_FROM
    msg["To"] = OWNER_NOTIFY
    msg.set_content(body)
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20) as s:
            s.starttls()
            s.login(SMTP_USER, SMTP_PASS)
            s.send_message(msg)
        audit("sistema", "aviso_enviado", OWNER_NOTIFY, subject)
        return True
    except Exception as e:  # el flujo del estudiante nunca debe romperse por el correo
        audit("sistema", "aviso_fallo", OWNER_NOTIFY, f"{subject} | {type(e).__name__}")
        print(f"[aviso-fallo] {subject}: {e}", flush=True)
        return False

def record_ref_click(request, code):
    """Registra la visita a un enlace de referido (solo si el código existe)."""
    code = (code or "").strip().upper()[:20]
    if not code or not code.replace("_", "").isalnum():
        return
    try:
        with get_db() as c:
            ref = c.execute("SELECT id FROM users WHERE ref_code=?", (code,)).fetchone()
            if ref:
                c.execute("INSERT INTO ref_clicks(referrer_id,ref_code,campaign,at) VALUES(?,?,?,?)",
                          (ref["id"], code, (request.query_params.get("utm_campaign") or "")[:60] or None, now()))
    except sqlite3.OperationalError:
        pass

def record_payment(uid, invoice_id, subscription_id, variant, kind, amount, currency, status="pagado"):
    """Registra un pago real confirmado por webhook (idempotente por invoice_id)."""
    try:
        with get_db() as c:
            c.execute("""INSERT INTO payments(user_id,invoice_id,subscription_id,variant_id,kind,amount,currency,status,created,updated_at)
                         VALUES(?,?,?,?,?,?,?,?,?,?)
                         ON CONFLICT(invoice_id) DO UPDATE SET status=excluded.status, updated_at=excluded.updated_at""",
                      (int(uid), str(invoice_id), str(subscription_id or ""), str(variant or ""), kind,
                       int(amount or 0), currency or "USD", status, now(), now()))
    except (sqlite3.OperationalError, TypeError, ValueError):
        pass

def render(request, name, **ctx):
    u = current_user(request)
    support_unread = 0
    try:
        with get_db() as c:
            if is_admin(u):
                support_unread = c.execute("SELECT COUNT(*) FROM support_messages WHERE sender_role='student' AND read_at IS NULL").fetchone()[0]
            elif u:
                support_unread = c.execute("""SELECT COUNT(*) FROM support_messages m
                    JOIN support_threads t ON t.id=m.thread_id
                    WHERE t.user_id=? AND m.sender_role='admin' AND m.read_at IS NULL""", (u["id"],)).fetchone()[0]
    except sqlite3.OperationalError:
        pass
    return tpl.TemplateResponse(request, name, {
        "user": u, "support_unread": support_unread, "price": PRICE, "alumni_price": ALUMNI_PRICE, "dev": DEV, "asset_v": asset_v(),
        "ref_text": f"{REF_FIXED:g} USD" if REF_FIXED > 0 else f"{REF_PCT:g}%",
        "ref_when": ("por la primera suscripción de cada persona que se registre con tu enlace" if REF_MONTHS == 1
                     else f"por cada uno de los primeros {REF_MONTHS} pagos de cada persona que se registre con tu enlace"),
        "ref_months": REF_MONTHS, "ref_min": REF_MIN, "ref_window_days": REF_WINDOW_DAYS, "contact": CONTACT,
        "business_name": BUSINESS_NAME, "business_country": BUSINESS_COUNTRY,
        "business_address": BUSINESS_ADDRESS, "governing_law": GOVERNING_LAW,
        "refund_policy": REFUND_POLICY, "legal_ready": LEGAL_READY,
        "stripe_ready": STRIPE_READY, "stripe_alumni_ready": bool(STRIPE_KEY and STRIPE_ALUMNI_PRICE and STRIPE_HOOK),
        "adm": is_admin(u), "editorok": is_editor(u), "refok": ref_eligible(u),
        "active": bool(u) and is_active(u), "mail_ready": MAIL_READY,
        "renewal_drop": bool(STRIPE_ALUMNI_PRICE),
        "completed": course_complete(u), "site": site_content(True), **ctx})

def gate(request):
    u = current_user(request)
    if not u: return None, RedirectResponse("/login", 303)
    if not is_active(u): return u, RedirectResponse("/suscribirse", 303)
    return u, None

def admin_only(u):
    return u if is_admin(u) else None


# ---------- paginas publicas ----------
@app.get("/")
def home(request: Request):
    remember_ref(request)
    if request.query_params.get("ref"):
        record_ref_click(request, request.query_params.get("ref"))
    # El botón principal manda a COMPRAR si aún no hay acceso activo (no al aula):
    # sin sesión -> registro; registrado sin pago -> página de compra; con pago -> aula.
    u = current_user(request)
    if is_admin(u):
        return RedirectResponse("/admin/panel", 303)
    if u and is_active(u):
        cta, cta_label = "/curso", "Ir a mi curso"
    elif u:
        cta, cta_label = "/suscribirse", "Comprar el curso"
    else:
        cta, cta_label = "/registro", None
    done_count = len(done_keys(u["id"])) if u and is_active(u) and not is_admin(u) else 0
    total_lessons = len(CURSO) * LESSONS_PER_MODULE
    return render(request, "home.html", modules=CURSO, n=LESSONS_PER_MODULE, preview=True,
                  cta=cta, cta_label=cta_label, done_count=done_count,
                  total_lessons=total_lessons)

@app.get("/muestra")
def preview(request: Request):
    # Demostración comercial pública y limitada: solo los primeros cuatro pasos
    # de la primera clase. No incluye preguntas, respuestas ni el resto del curso.
    data = lesson_data(1, 1)
    if not data:
        return render(request, "muestra_no_disponible.html")
    sample = dict(data)
    sample["steps"] = list(data.get("steps", []))[:4]
    sample["questions"] = []
    sample["video_url"] = ""
    return render(request, "leccion.html", m=1, l=1, lesson=sample,
                  mod=CURSO[0], pos=None, preview=True)

@app.get("/terminos")
def terms(request: Request): return render(request, "terminos.html")

@app.get("/privacidad")
def privacy(request: Request): return render(request, "privacidad.html")

@app.get("/healthz")
def healthz():
    try:
        with get_db() as c:
            c.execute("SELECT 1").fetchone()
        return {"status": "ok", "database": "ok", "audio_storage": _r2_status()}
    except sqlite3.Error:
        return JSONResponse({"status": "degraded", "database": "error"}, status_code=503)

@app.get("/verificar")
def verify_form(request: Request):
    return render(request, "verificar.html", cert=None, searched=False)

@app.get("/verificar/{code}")
def verify(request: Request, code: str):
    with get_db() as c:
        r = c.execute("SELECT * FROM certs WHERE code=?", (code.upper(),)).fetchone()
    return render(request, "verificar.html", cert=r, searched=True)


# ---------- registro, login, pago ----------
@app.get("/registro")
def register_form(request: Request):
    remember_ref(request)
    return render(request, "registro.html", error=None)

@app.post("/registro")
def register(request: Request, name: str = Form(...), email: str = Form(...), country: str = Form(...),
             password: str = Form(...), password2: str = Form(...), terms: str = Form(None)):
    if auth_is_limited(request): raise HTTPException(429, "Demasiados intentos. Espera 15 minutos e inténtalo de nuevo.")
    auth_is_limited(request, record=True)
    email = email.strip().lower()
    err = None
    if len(name.strip()) < 3: err = "Escribe tu nombre completo."
    elif not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email) or len(email) > 254: err = "Correo no válido."
    elif len(password) < 10 or len(password) > 128: err = "La contraseña debe tener entre 10 y 128 caracteres."
    elif password != password2: err = "Las contraseñas no coinciden."
    elif not terms: err = "Debes aceptar los términos y la política de privacidad."
    if err: return render(request, "registro.html", error=err)
    ref = (request.session.get("ref") or "").upper()
    try:
        with get_db() as c:
            if ref and not c.execute("SELECT 1 FROM users WHERE ref_code=?", (ref,)).fetchone(): ref = ""
            cur = c.execute("INSERT INTO users(email,pw,name,country,accepted_terms_at,created,referred_by) VALUES(?,?,?,?,?,?,?)",
                            (email, hash_pw(password), name.strip(), country.strip(), now(), now(), ref or None))
            c.commit()
            request.session.clear()
            request.session["uid"] = cur.lastrowid
            request.session["epoch"] = 0
    except sqlite3.IntegrityError:
        return render(request, "registro.html", error="Ese correo ya está registrado. Inicia sesión.")
    return RedirectResponse("/suscribirse", 303)

@app.get("/login")
def login_form(request: Request): return render(request, "login.html", error=None)

@app.post("/login")
def login(request: Request, email: str = Form(...), password: str = Form(...)):
    if auth_is_limited(request): raise HTTPException(429, "Demasiados intentos. Espera 15 minutos e inténtalo de nuevo.")
    with get_db() as c:
        u = c.execute("SELECT * FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
    if len(password) > 128 or not u or not check_pw(password, u["pw"]):
        auth_is_limited(request, record=True)
        return render(request, "login.html", error="Correo o contraseña incorrectos.")
    if u["admin_suspended"] and not is_admin(u):
        return render(request, "login.html", error="La cuenta está temporalmente suspendida. Contacta con soporte.")
    # Verificación en dos pasos: la contraseña sola no abre la sesión todavía.
    if u["totp_enabled"] and u["totp_secret"]:
        request.session.clear()
        request.session["pending_uid"] = u["id"]
        return render(request, "login_2fa.html", error=None)
    with get_db() as c:
        c.execute("DELETE FROM auth_attempts WHERE ip_hash=?", (auth_attempt_key(request),))
    request.session.clear()
    request.session["uid"] = u["id"]
    request.session["epoch"] = int(u["session_epoch"] or 0)
    # La administración aterriza en su centro de control; los estudiantes
    # entran al curso o completan la compra según su acceso.
    if is_admin(u): return RedirectResponse("/admin/panel", 303)
    return RedirectResponse("/curso" if is_active(u) else "/suscribirse", 303)

@app.get("/login/2fa")
def login_2fa_form(request: Request):
    if not request.session.get("pending_uid"):
        return RedirectResponse("/login", 303)
    return render(request, "login_2fa.html", error=None)

@app.post("/login/2fa")
def login_2fa_verify(request: Request, code: str = Form("")):
    if auth_is_limited(request):
        raise HTTPException(429, "Demasiados intentos. Espera 15 minutos e inténtalo de nuevo.")
    uid = request.session.get("pending_uid")
    if not uid:
        return RedirectResponse("/login", 303)
    with get_db() as c:
        u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u or not (u["totp_enabled"] and u["totp_secret"]) or not totp_verify(u["totp_secret"], code):
        auth_is_limited(request, record=True)
        return render(request, "login_2fa.html", error="Código incorrecto o caducado. Revisa la hora de tu dispositivo e inténtalo de nuevo.")
    if u["admin_suspended"] and not is_admin(u):
        return render(request, "login_2fa.html", error="La cuenta está temporalmente suspendida. Contacta con soporte.")
    with get_db() as c:
        c.execute("DELETE FROM auth_attempts WHERE ip_hash=?", (auth_attempt_key(request),))
    request.session.clear()
    request.session["uid"] = u["id"]
    request.session["epoch"] = int(u["session_epoch"] or 0)
    if is_admin(u): return RedirectResponse("/admin/panel", 303)
    return RedirectResponse("/curso" if is_active(u) else "/suscribirse", 303)

@app.post("/salir")
def logout(request: Request):
    request.session.clear(); return RedirectResponse("/", 303)

@app.get("/suscribirse")
def subscribe(request: Request):
    u = current_user(request)
    if not u: return RedirectResponse("/registro", 303)
    adm = is_admin(u)
    # Los administradores no deben entrar al checkout como si fueran estudiantes.
    if adm: return RedirectResponse("/admin/panel", 303)
    if is_active(u): return RedirectResponse("/curso", 303)
    return render(request, "suscribirse.html", modules=CURSO, n=LESSONS_PER_MODULE,
                  completed=course_complete(u), alumni_ok=bool(STRIPE_ALUMNI_PRICE),
                  adm=adm, public_base_hint=public_base(request),
                  diagnostics=config_diagnostics(request) if adm else [])

@app.post("/pagar/stripe")
def pay_stripe(request: Request, kind: str = Form("principal")):
    """Compra con tarjeta vía Stripe Checkout (solo si está configurado)."""
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    kind = "alumni" if kind == "alumni" else "principal"
    if kind == "alumni":
        if not (course_complete(u) or is_admin(u)): return RedirectResponse("/curso", 303)
        if alumni_active(u): return RedirectResponse("/referidos", 303)
        # Con suscripción principal activa ya paga la renovación (10 USD):
        # no se crea una segunda suscripción alumni (doble cobro).
        if u["sub_status"] in ("active", "on_trial"): return RedirectResponse("/referidos", 303)
    elif is_active(u):
        return RedirectResponse("/curso", 303)
    if not LEGAL_READY:
        raise HTTPException(503, "Antes de vender, completa los datos legales y comerciales en las variables de entorno.")
    if not STRIPE_READY:
        raise HTTPException(503, "Stripe todavía no está configurado. Contacta con soporte.")
    price_id = STRIPE_ALUMNI_PRICE if kind == "alumni" else STRIPE_PRICE
    if not price_id:
        raise HTTPException(503, "Este plan todavía no está configurado en Stripe.")
    base = public_base(request)
    form = {
        "mode": "subscription",
        "success_url": f"{base}/curso",
        "cancel_url": f"{base}/suscribirse",
        "client_reference_id": str(u["id"]),
        "customer_email": u["email"],
        "line_items[0][price]": price_id,
        "line_items[0][quantity]": "1",
        # Managed Payments (activado por defecto en algunas cuentas) exige
        # código fiscal en el producto; se desactiva en la sesión para no
        # bloquear el checkout.
        "managed_payments[enabled]": "false",
        "metadata[kind]": kind,
        "metadata[user_id]": str(u["id"]),
        "subscription_data[metadata][kind]": kind,
        "subscription_data[metadata][user_id]": str(u["id"]),
    }
    try:
        r = httpx.post("https://api.stripe.com/v1/checkout/sessions", data=form,
                       headers={"Authorization": f"Bearer {STRIPE_KEY}"}, timeout=20)
        r.raise_for_status()
        checkout_url = r.json()["url"]
    except httpx.HTTPError as e:
        detail = ""
        try:
            detail = e.response.json().get("error", {}).get("message", "") if e.response is not None else ""
        except Exception:
            pass
        print(f"[stripe-checkout-error] usuario {u['id']}: {detail or e}", flush=True)
        raise HTTPException(502, "No se pudo iniciar el pago. Intenta de nuevo o contacta con soporte.")
    except (KeyError, ValueError):
        raise HTTPException(502, "No se pudo iniciar el pago. Intenta de nuevo o contacta con soporte.")
    return RedirectResponse(checkout_url, 303)

def _stripe_uid(obj):
    """Identifica al usuario de un objeto de Stripe (sesión, factura o suscripción)."""
    ref = obj.get("client_reference_id") or (obj.get("metadata") or {}).get("user_id")
    try:
        if ref: return int(ref)
    except (TypeError, ValueError):
        pass
    email = (obj.get("customer_email") or "").strip().lower()
    sub_id = str(obj.get("subscription") or obj.get("id") or "")
    with get_db() as c:
        if email:
            row = c.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
            if row: return row["id"]
        if sub_id and sub_id.startswith("sub_"):
            row = c.execute("SELECT id FROM users WHERE sub_id=?", (sub_id,)).fetchone()
            if row: return row["id"]
    return None

def _stripe_apply(uid, invoice_id, subscription_id, kind, amount_cents, currency, price_id):
    """Aplica un pago confirmado por Stripe. Devuelve False si ya estaba registrado
    (checkout.session.completed e invoice.paid pueden describir el mismo primer pago)."""
    if not uid or not invoice_id:
        return False
    with get_db() as c:
        if c.execute("SELECT 1 FROM payments WHERE invoice_id=?", (str(invoice_id),)).fetchone():
            return False
        if kind == "alumni":
            cur = c.execute("SELECT alumni_until FROM users WHERE id=?", (uid,)).fetchone()
            t0 = parse_dt(cur["alumni_until"]) if cur and cur["alumni_until"] else datetime.now(timezone.utc)
            base_t = max(t0, datetime.now(timezone.utc))
            c.execute("UPDATE users SET alumni_until=? WHERE id=?",
                      ((base_t + timedelta(days=30)).isoformat(timespec="seconds"), uid))
        else:
            c.execute("UPDATE users SET sub_status='active', sub_id=? WHERE id=?", (str(subscription_id or ""), uid))
            paid_user = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
            grant_referral_commission(c, paid_user, invoice_id, amount_cents, currency)
    record_payment(uid, invoice_id, subscription_id, price_id, kind, amount_cents, currency)
    return True

def _stripe_ensure_renewal_schedule(subscription_id):
    """Programa la renovación automática de la suscripción principal: 29 USD
    el primer mes y el precio alumni (10 USD) a partir del segundo mes,
    mediante un schedule de suscripción de Stripe.

    Idempotente: si la suscripción ya tiene schedule, no hace nada. Solo se
    activa si STRIPE_ALUMNI_PRICE_ID está configurado; sin él la suscripción
    renueva a 29 USD. Nunca lanza excepciones (el webhook debe responder 200)."""
    if not (STRIPE_KEY and STRIPE_PRICE and STRIPE_ALUMNI_PRICE and subscription_id):
        return False
    h = {"Authorization": f"Bearer {STRIPE_KEY}"}
    try:
        r = httpx.get(f"https://api.stripe.com/v1/subscriptions/{subscription_id}", headers=h, timeout=20)
        r.raise_for_status()
        sub = r.json()
        if sub.get("schedule"):
            return True  # ya tiene schedule (p. ej. reintento del webhook)
        items = ((sub.get("items") or {}).get("data") or [])
        period_end = items[0].get("current_period_end") if items else None
        if not period_end:
            return False
        form = {
            "subscription": subscription_id,
            "phases[0][end_date]": str(period_end),
            "phases[0][items][0][price]": STRIPE_PRICE,
            "phases[1][items][0][price]": STRIPE_ALUMNI_PRICE,
        }
        r2 = httpx.post("https://api.stripe.com/v1/subscription_schedules", data=form, headers=h, timeout=20)
        r2.raise_for_status()
        return True
    except (httpx.HTTPError, KeyError, ValueError, TypeError):
        return False

@app.post("/webhooks/stripe")
async def stripe_webhook(request: Request):
    raw = await request.body()
    if not STRIPE_HOOK:
        raise HTTPException(503, "Webhook de Stripe no configurado")
    # Firma oficial de Stripe: v1 = HMAC_SHA256(secret, f"{timestamp}.{payload}")
    sig_header = request.headers.get("Stripe-Signature", "")
    parts = {}
    for kv in sig_header.split(","):
        if "=" in kv:
            k, v = kv.split("=", 1)
            parts[k.strip()] = v.strip()
    ts, v1 = parts.get("t", ""), parts.get("v1", "")
    expected = hmac.new(STRIPE_HOOK.encode(), f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()
    if not ts or not v1 or not hmac.compare_digest(v1, expected):
        raise HTTPException(401, "firma inválida")
    try:
        p = json.loads(raw)
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(400, "payload inválido")
    ev_id = str(p.get("id") or "")
    if not ev_id:
        raise HTTPException(400, "evento sin identificador")
    with get_db() as c:
        inserted = c.execute("INSERT OR IGNORE INTO processed_events(event_key,processed_at) VALUES(?,?)",
                             (f"stripe:{ev_id}", now())).rowcount
    if not inserted:
        return {"ok": True, "duplicate": True}
    ev = p.get("type", "")
    obj = (p.get("data") or {}).get("object") or {}
    uid = _stripe_uid(obj)

    if ev == "checkout.session.completed" and obj.get("payment_status") == "paid":
        if uid:
            kind = (obj.get("metadata") or {}).get("kind", "principal")
            _stripe_apply(uid, str(obj.get("payment_intent") or obj.get("id")), obj.get("subscription"),
                          kind, int(obj.get("amount_total") or 0), (obj.get("currency") or "USD").upper(),
                          STRIPE_ALUMNI_PRICE if kind == "alumni" else STRIPE_PRICE)
            if kind == "principal":
                # 29 USD el primer mes; desde el segundo, renovación a 10 USD.
                _stripe_ensure_renewal_schedule(obj.get("subscription"))
    elif ev == "invoice.paid":
        if uid:
            price_id = ""
            try:
                price_id = obj["lines"]["data"][0]["price"]["id"]
            except (KeyError, TypeError, IndexError):
                pass
            sub_id = str(obj.get("subscription") or "")
            kind = "principal"
            if STRIPE_ALUMNI_PRICE and price_id == STRIPE_ALUMNI_PRICE:
                # El precio de 10 USD también es la renovación automática de la
                # suscripción principal: solo es "alumni" si viene de OTRA
                # suscripción distinta de la principal del usuario.
                with get_db() as c:
                    row = c.execute("SELECT sub_id FROM users WHERE id=?", (uid,)).fetchone()
                if not row or (row["sub_id"] or "") != sub_id:
                    kind = "alumni"
            _stripe_apply(uid, str(obj.get("payment_intent") or obj.get("id")), obj.get("subscription"),
                          kind, int(obj.get("amount_paid") or 0), (obj.get("currency") or "USD").upper(), price_id)
            if kind == "principal" and obj.get("billing_reason") == "subscription_create":
                _stripe_ensure_renewal_schedule(sub_id)  # respaldo si falló en el checkout
    elif ev == "charge.refunded":
        pi = str(obj.get("payment_intent") or "")
        if pi:
            with get_db() as c:
                pay = c.execute("SELECT user_id,currency,kind FROM payments WHERE invoice_id=?", (pi,)).fetchone()
            if pay and pay["kind"] != "reembolso":
                with get_db() as c:
                    c.execute("UPDATE commissions SET status='reversada', updated_at=? WHERE invoice_id=?", (now(), pi))
                record_payment(pay["user_id"], pi, None, "", "reembolso",
                               int(obj.get("amount_refunded") or 0), pay["currency"], status="reembolsado")
    elif ev in ("customer.subscription.deleted", "customer.subscription.updated"):
        status = obj.get("status")
        if ev.endswith("deleted") or status in ("canceled", "unpaid", "incomplete_expired"):
            new_status = "cancelled"
        elif status in ("active", "trialing"):
            new_status = "active"
        elif status == "paused":
            new_status = "paused"
        else:
            new_status = None
        if uid and new_status:
            with get_db() as c:
                if new_status == "active":
                    # solo si la suscripción del evento es la vigente del usuario
                    c.execute("UPDATE users SET sub_status='active' WHERE id=? AND sub_id=?", (uid, str(obj.get("id") or "")))
                else:
                    c.execute("UPDATE users SET sub_status=? WHERE id=? AND (sub_id=? OR sub_id IS NULL OR sub_id='')",
                              (new_status, uid, str(obj.get("id") or "")))
    return {"ok": True}


def grant_referral_commission(c, paid_user, invoice_id, base_cents, currency="USD"):
    """Crea la comisión de referido de un pago REAL ya confirmado (Stripe).

    Reglas: solo si el pagador se registró con un código válido, nunca por
    autorreferido, máximo REF_MONTHS pagos por referido, monto configurado
    (fijo con tope del 80 % del pago, o porcentaje) e idempotente por invoice.
    `c` es una conexión abierta; el llamador hace commit."""
    if not paid_user or not paid_user["referred_by"] or not invoice_id:
        return
    ref = c.execute("SELECT id FROM users WHERE ref_code=?", (paid_user["referred_by"],)).fetchone()
    if not ref or ref["id"] == paid_user["id"]:
        return
    n = c.execute("SELECT COUNT(*) FROM commissions WHERE referred_id=? AND status!='reversada'",
                  (paid_user["id"],)).fetchone()[0]
    amt = min(int(REF_FIXED * 100), base_cents * 80 // 100) if REF_FIXED > 0 else int(base_cents * REF_PCT / 100)
    if n < REF_MONTHS and amt > 0:
        c.execute("INSERT OR IGNORE INTO commissions(referrer_id,referred_id,invoice_id,amount,currency,created) VALUES(?,?,?,?,?,?)",
                  (ref["id"], paid_user["id"], str(invoice_id), amt, (currency or "USD").upper(), now()))

if DEV:
    @app.get("/dev/activar")
    def dev_activate(request: Request):
        u = current_user(request)
        if u:
            with get_db() as c:
                c.execute("UPDATE users SET sub_status='active' WHERE id=?", (u["id"],)); c.commit()
        return RedirectResponse("/curso", 303)

    @app.get("/dev/alumni")
    def dev_alumni(request: Request):
        u = current_user(request)
        if u:
            t = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(timespec="seconds")
            with get_db() as c:
                c.execute("UPDATE users SET alumni_until=? WHERE id=?", (t, u["id"])); c.commit()
        return RedirectResponse("/referidos", 303)

    @app.get("/dev/completar")
    def dev_complete(request: Request):
        """Solo pruebas: marca todas las clases como aprobadas y redirige al certificado final."""
        u = current_user(request)
        if u:
            with get_db() as c:
                for m in CURSO:
                    for i in range(1, LESSONS_PER_MODULE + 1):
                        c.execute("INSERT OR REPLACE INTO progress(user_id,key,score,at) VALUES(?,?,?,?)",
                                  (u["id"], f"{m['n']}-{i}", 90, now()))
                c.commit()
        return RedirectResponse("/certificado/final", 303)


# ---------- curso ----------
@app.get("/curso")
def dashboard(request: Request):
    u, redir = gate(request)
    if redir: return redir
    done = done_keys(u["id"])
    adm = is_admin(u)
    mods = []
    for m in CURSO:
        n = m["n"]
        lessons = []
        for i in range(1, LESSONS_PER_MODULE + 1):
            has = lesson_data(n, i) is not None
            state = "done" if f"{n}-{i}" in done else ("open" if can_open(u, done, n, i) and has else
                    ("soon" if can_open(u, done, n, i) and not has else "locked"))
            title = m["lessons"][i - 1] if i <= len(m["lessons"]) else f"Clase {i}"
            lessons.append({"i": i, "title": title, "state": state})
        mods.append({**m, "open": adm or is_test_student(u) or module_open(done, n), "done": module_done(done, n),
                     "count": sum(1 for x in lessons if x["state"] == "done"), "lessons": lessons})
    return render(request, "curso.html", mods=mods, n=LESSONS_PER_MODULE,
                  all_done=all(x["done"] for x in mods), admin=adm, test_student=is_test_student(u),
                  has_final_cert=bool(u["course_completed_at"]))

def support_csrf(request: Request):
    token = request.session.get("support_csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["support_csrf"] = token
    return token

def check_support_csrf(request: Request, token: str):
    expected = request.session.get("support_csrf", "")
    if not expected or not token or not hmac.compare_digest(expected, token):
        raise HTTPException(403, "Formulario vencido. Recarga la página e inténtalo de nuevo.")

@app.get("/soporte/no-leidos")
def support_unread_endpoint(request: Request):
    u = current_user(request)
    if not u: raise HTTPException(401, "Inicia sesión para consultar tus mensajes.")
    with get_db() as c:
        if is_admin(u):
            count = c.execute("SELECT COUNT(*) FROM support_messages WHERE sender_role='student' AND read_at IS NULL").fetchone()[0]
        else:
            count = c.execute("""SELECT COUNT(*) FROM support_messages m JOIN support_threads t ON t.id=m.thread_id
                                WHERE t.user_id=? AND m.sender_role='admin' AND m.read_at IS NULL""", (u["id"],)).fetchone()[0]
    return JSONResponse({"count": count}, headers={"Cache-Control": "no-store"})

def _support_messages(c, thread_id):
    rows = c.execute("SELECT * FROM support_messages WHERE thread_id=? ORDER BY id", (thread_id,)).fetchall()
    if not rows: return []
    ids = [r["id"] for r in rows]
    marks = ",".join("?" for _ in ids)
    attachments = c.execute(f"SELECT * FROM support_attachments WHERE message_id IN ({marks}) ORDER BY id", ids).fetchall()
    by_message = {}
    for a in attachments: by_message.setdefault(a["message_id"], []).append(a)
    return [{**dict(r), "attachments": by_message.get(r["id"], [])} for r in rows]

async def _store_support_images(uploads):
    uploads = [u for u in (uploads or []) if u and u.filename]
    if len(uploads) > 3:
        for u in uploads: await u.close()
        raise HTTPException(413, "Adjunta como máximo 3 imágenes por mensaje.")
    saved = []
    try:
        for upload in uploads:
            raw = await upload.read(5 * 1024 * 1024 + 1)
            if len(raw) > 5 * 1024 * 1024:
                raise HTTPException(413, "Cada imagen debe pesar como máximo 5 MB.")
            if Image is None: raise HTTPException(503, "El procesador de imágenes no está disponible.")
            try:
                source = Image.open(io.BytesIO(raw))
                if source.format not in {"JPEG", "PNG", "WEBP"} or source.width * source.height > 20_000_000:
                    raise ValueError
                source.load()
                cleaned = source.convert("RGB")
                cleaned.thumbnail((2200, 2200))
                key = secrets.token_hex(24) + ".webp"
                cleaned.save(SUPPORT_DIR / key, format="WEBP", quality=84, method=5)
            except Exception:
                raise HTTPException(400, "Una captura no es válida. Usa JPG, PNG o WEBP de hasta 20 megapíxeles.")
            name = re.sub(r"[\x00-\x1f\x7f]", "", Path(upload.filename or "captura").name)[:160] or "captura"
            saved.append({"storage_key": key, "original_name": name, "size_bytes": len(raw)})
        return saved
    except Exception:
        for a in saved:
            (SUPPORT_DIR / a["storage_key"]).unlink(missing_ok=True)
        raise
    finally:
        for upload in uploads: await upload.close()

@app.get("/soporte/adjunto/{attachment_id}")
def support_attachment(request: Request, attachment_id: int):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    with get_db() as c:
        row = c.execute("""SELECT a.*,t.user_id FROM support_attachments a
                           JOIN support_messages m ON m.id=a.message_id
                           JOIN support_threads t ON t.id=m.thread_id WHERE a.id=?""", (attachment_id,)).fetchone()
    if not row or (not is_admin(u) and row["user_id"] != u["id"]):
        raise HTTPException(404, "Captura no encontrada.")
    path = SUPPORT_DIR / row["storage_key"]
    if not path.is_file(): raise HTTPException(404, "El archivo ya no está disponible.")
    return FileResponse(path, media_type="image/webp", headers={
        "Cache-Control": "private, no-store", "Content-Disposition": 'inline; filename="captura.webp"'
    })

@app.get("/soporte")
def student_support_inbox(request: Request):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    if is_admin(u): return RedirectResponse("/admin/panel#soporte", 303)
    with get_db() as c:
        threads = c.execute("""SELECT t.*,
            (SELECT body FROM support_messages m WHERE m.thread_id=t.id ORDER BY m.id DESC LIMIT 1) AS last_body,
            (SELECT sender_role FROM support_messages m WHERE m.thread_id=t.id ORDER BY m.id DESC LIMIT 1) AS last_sender,
            (SELECT created_at FROM support_messages m WHERE m.thread_id=t.id ORDER BY m.id DESC LIMIT 1) AS last_at,
            (SELECT COUNT(*) FROM support_messages m WHERE m.thread_id=t.id AND m.sender_role='admin' AND m.read_at IS NULL) AS unread
            FROM support_threads t WHERE t.user_id=? ORDER BY unread DESC,t.updated_at DESC""", (u["id"],)).fetchall()
    unread_total = sum(t["unread"] for t in threads)
    return render(request, "soporte_bandeja.html", threads=threads, unread_total=unread_total,
                  sent=request.query_params.get("enviado") == "1")

@app.get("/soporte/nuevo")
def student_support_new(request: Request):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    if is_admin(u): return RedirectResponse("/admin/panel#soporte", 303)
    return render(request, "soporte.html", thread=None, messages=[],
                  support_token=support_csrf(request), sent=False)

@app.get("/soporte/{thread_id:int}")
def student_support_thread(request: Request, thread_id: int):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    if is_admin(u): return RedirectResponse("/admin/panel#soporte", 303)
    with get_db() as c:
        thread = c.execute("SELECT * FROM support_threads WHERE id=? AND user_id=?", (thread_id, u["id"])).fetchone()
        if not thread: raise HTTPException(404, "Conversación no encontrada.")
        c.execute("UPDATE support_messages SET read_at=? WHERE thread_id=? AND sender_role='admin' AND read_at IS NULL",
                  (now(), thread_id))
        messages = _support_messages(c, thread_id)
    return render(request, "soporte.html", thread=thread, messages=messages,
                  support_token=support_csrf(request), sent=request.query_params.get("enviado") == "1")

@app.post("/soporte")
async def student_support_send(request: Request, body: str = Form(""), subject: str = Form(""),
                               thread_id: int | None = Form(None), csrf: str = Form(...),
                               images: list[UploadFile] = File(default=[])):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    if is_admin(u): return RedirectResponse("/admin/panel#soporte", 303)
    check_support_csrf(request, csrf)
    body = body.strip()
    subject = subject.strip()[:120]
    uploads = [image for image in images if image and image.filename]
    if len(body) > 5000 or (not body and not uploads):
        raise HTTPException(400, "Escribe un mensaje o adjunta una captura (máximo 5,000 caracteres).")
    with get_db() as c:
        current_thread = c.execute("SELECT id FROM support_threads WHERE id=? AND user_id=?", (thread_id, u["id"])).fetchone() if thread_id else None
    if thread_id and not current_thread:
        raise HTTPException(404, "Conversación no encontrada.")
    if not thread_id and not subject:
        raise HTTPException(400, "Escribe un asunto para iniciar una conversación.")
    stored = await _store_support_images(uploads)
    try:
        with get_db() as c:
            if thread_id:
                c.execute("UPDATE support_threads SET status='abierto',updated_at=? WHERE id=?", (now(), thread_id))
            else:
                cur = c.execute("INSERT INTO support_threads(user_id,subject,status,created_at,updated_at) VALUES(?,?,'abierto',?,?)",
                                (u["id"], subject, now(), now()))
                thread_id = cur.lastrowid
            message = c.execute("INSERT INTO support_messages(thread_id,sender_id,sender_role,body,created_at) VALUES(?,?,'student',?,?)",
                                (thread_id, u["id"], body or "Adjuntó una captura.", now()))
            for image in stored:
                c.execute("INSERT INTO support_attachments(message_id,storage_key,original_name,size_bytes,created_at) VALUES(?,?,?,?,?)",
                          (message.lastrowid, image["storage_key"], image["original_name"], image["size_bytes"], now()))
    except Exception:
        for image in stored: (SUPPORT_DIR / image["storage_key"]).unlink(missing_ok=True)
        raise
    return RedirectResponse(f"/soporte/{thread_id}?enviado=1", 303)

@app.get("/admin/soporte/{thread_id}")
def admin_support_thread(request: Request, thread_id: int):
    u = current_user(request)
    if not admin_only(u): return RedirectResponse("/login", 303)
    with get_db() as c:
        thread = c.execute("""SELECT t.*,us.name AS user_name,us.email AS user_email
                              FROM support_threads t JOIN users us ON us.id=t.user_id WHERE t.id=?""", (thread_id,)).fetchone()
        if not thread: raise HTTPException(404, "Conversación no encontrada.")
        c.execute("UPDATE support_messages SET read_at=? WHERE thread_id=? AND sender_role='student' AND read_at IS NULL",
                  (now(), thread_id))
        messages = _support_messages(c, thread_id)
    return render(request, "admin_soporte.html", thread=thread, messages=messages,
                  support_token=support_csrf(request))

@app.post("/admin/soporte/{thread_id}")
def admin_support_action(request: Request, thread_id: int, body: str = Form(""),
                         action: str = Form("reply"), csrf: str = Form(...)):
    u = current_user(request)
    if not admin_only(u): raise HTTPException(403)
    check_support_csrf(request, csrf)
    with get_db() as c:
        thread = c.execute("SELECT * FROM support_threads WHERE id=?", (thread_id,)).fetchone()
        if not thread: raise HTTPException(404, "Conversación no encontrada.")
        if action == "close":
            c.execute("UPDATE support_threads SET status='cerrado',updated_at=? WHERE id=?", (now(), thread_id))
        elif action == "reply":
            body = body.strip()
            if not body or len(body) > 5000:
                raise HTTPException(400, "Escribe una respuesta de hasta 5,000 caracteres.")
            c.execute("INSERT INTO support_messages(thread_id,sender_id,sender_role,body,created_at) VALUES(?,?,'admin',?,?)",
                      (thread_id, u["id"], body, now()))
            c.execute("UPDATE support_threads SET status='respondido',updated_at=? WHERE id=?", (now(), thread_id))
        else:
            raise HTTPException(400, "Acción de soporte no válida.")
    audit(u["email"], "responder_soporte" if action == "reply" else "cerrar_soporte", thread_id)
    return RedirectResponse(f"/admin/soporte/{thread_id}", 303)

@app.get("/panel")
def student_panel(request: Request):
    """Panel personal del estudiante: progreso real, resultados, certificados,
    pagos y estado de suscripción calculados desde la base de datos."""
    u, redir = gate(request)
    if redir: return redir
    if is_admin(u): return RedirectResponse("/admin/panel", 303)
    done = done_keys(u["id"])
    total = len(CURSO) * LESSONS_PER_MODULE
    approved = len(done)
    # Al completar el curso el código de referido se activa automáticamente:
    # el panel lo muestra con su enlace y el formulario de retiro.
    code = u["ref_code"]
    if course_complete(u) and not code:
        code = ensure_ref_code(u)
    link = f"{public_base(request)}/?ref={code}" if code else ""
    with get_db() as c:
        scores = c.execute("SELECT key,score,at FROM progress WHERE user_id=? ORDER BY at DESC", (u["id"],)).fetchall()
        attempts = c.execute("SELECT key,score,passed,at FROM exam_attempts WHERE user_id=? ORDER BY id DESC LIMIT 15", (u["id"],)).fetchall()
        certs = c.execute("SELECT * FROM certs WHERE user_id=? ORDER BY issued DESC", (u["id"],)).fetchall()
        payments = c.execute("SELECT * FROM payments WHERE user_id=? ORDER BY created DESC", (u["id"],)).fetchall()
        payouts = []
        if code:
            payouts = c.execute("SELECT * FROM payout_requests WHERE user_id=? ORDER BY id DESC", (u["id"],)).fetchall()
        sums = {r["status"]: r["s"] for r in c.execute(
            "SELECT status, COALESCE(SUM(amount),0) s FROM commissions WHERE referrer_id=? GROUP BY status",
            (u["id"],)).fetchall()}
    mods = []
    for m in CURSO:
        cnt = sum(1 for i in range(1, LESSONS_PER_MODULE + 1) if f"{m['n']}-{i}" in done)
        mods.append({**m, "count": cnt, "pct": cnt * 100 // LESSONS_PER_MODULE})
    sub_label = "Suspendida por administración" if u["admin_suspended"] else (
        "Alumni activa" if alumni_active(u) else
        {"active": "Activa", "on_trial": "Periodo de prueba", "cancelled": "Cancelada (acceso hasta el fin del periodo)",
         "paused": "Pausada", "expired": "Vencida"}.get(u["sub_status"] or "none", u["sub_status"] or "Sin suscripción"))
    return render(request, "panel.html", mods=mods, approved=approved, total=total,
                  pct=(approved * 100 // total if total else 0), scores=scores, attempts=attempts,
                  certs=certs, payments=payments, payouts=payouts, sub_label=sub_label,
                  wstate=ref_window_state(u)[0], code=code, link=link,
                  pend=sums.get("pendiente", 0), solic=sums.get("solicitada", 0),
                  paid=sums.get("pagada", 0), ref_min_cents=int(float(REF_MIN) * 100), ref_min=REF_MIN)

def _profile_page(request, error=None, ok=False):
    """Renderiza /perfil con el estado real de la verificación en dos pasos."""
    u = current_user(request)
    return render(request, "perfil.html", error=error, ok=ok,
                  totp_enabled=bool(u and u["totp_enabled"]),
                  totp_pending=request.session.get("totp_pending", ""))

@app.get("/perfil")
def profile_form(request: Request):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    return _profile_page(request, ok=bool(request.query_params.get("ok")))

@app.post("/perfil")
def profile_update(request: Request, name: str = Form(...), country: str = Form("")):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    if len(name.strip()) < 3:
        return _profile_page(request, error="Escribe tu nombre completo.")
    with get_db() as c:
        c.execute("UPDATE users SET name=?, country=? WHERE id=?", (name.strip()[:120], country.strip()[:80], u["id"]))
    return RedirectResponse("/perfil?ok=1", 303)

@app.post("/perfil/password")
def profile_password(request: Request, current: str = Form(...), new: str = Form(...), new2: str = Form(...)):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    if len(new) < 10 or len(new) > 128 or new != new2:
        return _profile_page(request, error="La contraseña nueva debe tener entre 10 y 128 caracteres y coincidir.")
    if not check_pw(current, u["pw"]):
        return _profile_page(request, error="La contraseña actual no es correcta.")
    with get_db() as c:
        # session_epoch+1 invalida todas las cookies de sesión antiguas
        # (incluida una posible sesión robada), manteniendo viva esta.
        c.execute("UPDATE users SET pw=?, session_epoch=COALESCE(session_epoch,0)+1 WHERE id=?",
                  (hash_pw(new), u["id"]))
        row = c.execute("SELECT session_epoch FROM users WHERE id=?", (u["id"],)).fetchone()
    request.session["epoch"] = int(row["session_epoch"] or 0)
    return RedirectResponse("/perfil?ok=1", 303)

@app.post("/perfil/2fa/iniciar")
def profile_2fa_start(request: Request):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    if u["totp_enabled"]:
        return RedirectResponse("/perfil", 303)
    request.session["totp_pending"] = totp_new_secret()
    return _profile_page(request)

@app.post("/perfil/2fa/confirmar")
def profile_2fa_confirm(request: Request, code: str = Form("")):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    secret = request.session.get("totp_pending") or ""
    if not secret or u["totp_enabled"]:
        return RedirectResponse("/perfil", 303)
    if not totp_verify(secret, code):
        return _profile_page(request, error="El código no coincide. Revisa la hora de tu teléfono e inténtalo de nuevo.")
    with get_db() as c:
        c.execute("UPDATE users SET totp_secret=?, totp_enabled=1 WHERE id=?", (secret, u["id"]))
    request.session.pop("totp_pending", None)
    audit(u["email"], "activar_2fa", u["id"])
    return _profile_page(request, ok=True)

@app.post("/perfil/2fa/desactivar")
def profile_2fa_off(request: Request, current: str = Form("")):
    u = current_user(request)
    if not u: return RedirectResponse("/login", 303)
    if not u["totp_enabled"]:
        return RedirectResponse("/perfil", 303)
    if not check_pw(current, u["pw"]):
        return _profile_page(request, error="La contraseña actual no es correcta para desactivar la verificación en dos pasos.")
    with get_db() as c:
        c.execute("UPDATE users SET totp_enabled=0, totp_secret=NULL WHERE id=?", (u["id"],))
    audit(u["email"], "desactivar_2fa", u["id"])
    return _profile_page(request, ok=True)

@app.get("/leccion/{m}/{l}")
def lesson(request: Request, m: int, l: int):
    u, redir = gate(request)
    if redir: return redir
    data = lesson_data(m, l)
    if not data or not can_open(u, done_keys(u["id"]), m, l): return RedirectResponse("/curso", 303)
    mod = CURSO[m - 1]
    with get_db() as c:
        r = c.execute("SELECT step,sent,reach,done FROM lesson_pos WHERE user_id=? AND key=?", (u["id"], f"{m}-{l}")).fetchone()
    return render(request, "leccion.html", m=m, l=l, lesson=data, mod=mod, pos=dict(r) if r else None)

def _lesson_audio_path(m: int, l: int, step: int) -> Path:
    return LESSON_AUDIO_DIR / f"m{m:02d}" / f"l{l:02d}" / f"step{step:02d}.mp3"

def _lesson_audio_phrase_filename(step: int, phrase: int, text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return f"step{step:02d}_phrase{phrase:02d}_{digest}.mp3"

def _lesson_audio_phrase_path(m: int, l: int, step: int, phrase: int, text: str | None = None) -> Path:
    filename = (_lesson_audio_phrase_filename(step, phrase, text) if text is not None
                else f"step{step:02d}_phrase{phrase:02d}.mp3")
    return LESSON_AUDIO_DIR / f"m{m:02d}" / f"l{l:02d}" / filename

def _audio_object_key(m: int, l: int, filename: str) -> str:
    return f"lesson-audio/m{m:02d}/l{l:02d}/{filename}"

def _r2_vars() -> dict:
    return {name: (os.getenv(name) or "").strip() for name in
            ("R2_ACCOUNT_ID", "R2_ENDPOINT_URL", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET_NAME")}

def _r2_status() -> str:
    """'r2' si está completo, 'incomplete' si hay variables a medias, 'local' si no hay ninguna."""
    values = _r2_vars()
    endpoint = values["R2_ENDPOINT_URL"] or values["R2_ACCOUNT_ID"]
    required = (endpoint, values["R2_ACCESS_KEY_ID"], values["R2_SECRET_ACCESS_KEY"], values["R2_BUCKET_NAME"])
    if all(required):
        return "r2"
    return "incomplete" if any(required) else "local"

def _r2_is_configured() -> bool:
    return _r2_status() != "local"

def _r2_client():
    required = ("R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET_NAME")
    missing = [name for name in required if not os.getenv(name)]
    endpoint = os.getenv("R2_ENDPOINT_URL", "").strip()
    account_id = os.getenv("R2_ACCOUNT_ID", "").strip()
    if not endpoint and account_id:
        endpoint = f"https://{account_id}.r2.cloudflarestorage.com"
    if missing or not endpoint:
        raise RuntimeError("Cloudflare R2 incompleto: configura R2_ACCOUNT_ID (o R2_ENDPOINT_URL), R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY y R2_BUCKET_NAME.")
    import boto3
    from botocore.config import Config
    return boto3.client("s3", endpoint_url=endpoint,
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"], region_name="auto",
        config=Config(signature_version="s3v4", retries={"max_attempts": 3, "mode": "standard"},
                      connect_timeout=10, read_timeout=60))

def _save_lesson_audio(m: int, l: int, filename: str, raw: bytes) -> None:
    if _r2_is_configured():
        _r2_client().put_object(Bucket=os.environ["R2_BUCKET_NAME"],
            Key=_audio_object_key(m, l, filename), Body=raw,
            ContentType="audio/mpeg", CacheControl="private, max-age=0, no-store")
        return
    destination = LESSON_AUDIO_DIR / f"m{m:02d}" / f"l{l:02d}" / filename
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + "." + secrets.token_hex(8) + ".tmp")
    try:
        temporary.write_bytes(raw)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)

def _read_lesson_audio(m: int, l: int, filename: str) -> bytes | None:
    if _r2_is_configured():
        try:
            result = _r2_client().get_object(Bucket=os.environ["R2_BUCKET_NAME"], Key=_audio_object_key(m, l, filename))
            return result["Body"].read()
        except Exception as exc:
            code = getattr(exc, "response", {}).get("Error", {}).get("Code", "")
            if code in {"NoSuchKey", "404", "NotFound"}:
                return None
            raise
    path = LESSON_AUDIO_DIR / f"m{m:02d}" / f"l{l:02d}" / filename
    return path.read_bytes() if path.is_file() else None

def _list_lesson_audio(m: int, l: int) -> set[str]:
    if _r2_is_configured():
        prefix = f"lesson-audio/m{m:02d}/l{l:02d}/"
        names = set()
        paginator = _r2_client().get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=os.environ["R2_BUCKET_NAME"], Prefix=prefix):
            names.update(item["Key"].rsplit("/", 1)[-1] for item in page.get("Contents", []))
        return names
    folder = LESSON_AUDIO_DIR / f"m{m:02d}" / f"l{l:02d}"
    return {path.name for path in folder.glob("step*.mp3")} if folder.is_dir() else set()

def _delete_lesson_audio(m: int, l: int, filenames: set[str] | None = None) -> None:
    if _r2_is_configured():
        names = filenames if filenames is not None else _list_lesson_audio(m, l)
        if names:
            prefix = f"lesson-audio/m{m:02d}/l{l:02d}/"
            _r2_client().delete_objects(Bucket=os.environ["R2_BUCKET_NAME"],
                Delete={"Objects": [{"Key": prefix + name} for name in sorted(names)], "Quiet": True})
        return
    folder = LESSON_AUDIO_DIR / f"m{m:02d}" / f"l{l:02d}"
    if folder.is_dir():
        for path in folder.glob("step*.mp3"):
            if filenames is None or path.name in filenames:
                path.unlink(missing_ok=True)
        try:
            folder.rmdir()
        except OSError:
            pass

def _lesson_audio_phrases(text: str) -> list[str]:
    protected = re.sub(r"(?<=\d)\.(?=\d)", "\0", str(text or ""))
    return [part.replace("\0", ".").strip()
            for part in re.findall(r"[^.!?]+[.!?]*", protected) if part.strip()]

def _lesson_audio_expected_map(data: dict) -> dict[str, str]:
    """Logical clip name -> content-addressed storage name for the current narration."""
    return {
        f"step{step_number:02d}_phrase{phrase_number:02d}.mp3":
            _lesson_audio_phrase_filename(step_number, phrase_number, phrase)
        for step_number, step in enumerate(data.get("steps", []), start=1)
        for phrase_number, phrase in enumerate(_lesson_audio_phrases(step.get("say", "")), start=1)
    }

def _clear_lesson_audio(m: int, l: int):
    _delete_lesson_audio(m, l)

def _audio_pipeline_authorized(request: Request) -> bool:
    supplied = request.headers.get("authorization", "")
    expected = f"Bearer {AUDIO_PIPELINE_TOKEN}" if AUDIO_PIPELINE_TOKEN else ""
    return bool(expected) and hmac.compare_digest(supplied, expected)

def _queue_lesson_audio(m: int, l: int) -> bool:
    if not GITHUB_TTS_DISPATCH_TOKEN: return False
    url = f"https://api.github.com/repos/{GITHUB_TTS_REPOSITORY}/dispatches"
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {GITHUB_TTS_DISPATCH_TOKEN}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    try:
        response = httpx.post(url, headers=headers, json={
            "event_type": "generate_lesson_audio",
            "client_payload": {"module": int(m), "lesson": int(l)},
        }, timeout=8.0)
        if response.status_code != 204:
            audit("system", "audio_dispatch_failed", f"{m}-{l}", f"GitHub HTTP {response.status_code}")
            return False
    except httpx.HTTPError as exc:
        audit("system", "audio_dispatch_failed", f"{m}-{l}", type(exc).__name__)
        return False
    audit("system", "audio_generation_queued", f"{m}-{l}")
    return True

@app.get("/internal/audio-pipeline/source/{m}/{l}")
def audio_pipeline_source(request: Request, m: int, l: int):
    if not _audio_pipeline_authorized(request): raise HTTPException(404)
    data = lesson_data(m, l)
    if not data: raise HTTPException(404, "Lección no disponible.")
    steps = data["steps"]
    expected = [f"step{s:02d}_phrase{p:02d}.mp3"
                for s, step in enumerate(steps, start=1)
                for p, _ in enumerate(_lesson_audio_phrases(step.get("say", "")), start=1)]
    return JSONResponse({"audio_storage_format": "phrase-sha256-v1", "module": m, "lesson": l,
                         "expected_clips": expected,
                         "steps": [{"say": str(step.get("say", ""))} for step in steps]},
                        headers={"Cache-Control": "no-store"})

@app.get("/internal/audio-pipeline/clips/{m}/{l}")
def audio_pipeline_clips(request: Request, m: int, l: int):
    """Clips ya guardados: permite reanudar una generación interrumpida sin repetir trabajo."""
    if not _audio_pipeline_authorized(request): raise HTTPException(404)
    if not lesson_data(m, l): raise HTTPException(404, "Lección no disponible.")
    try:
        existing = _list_lesson_audio(m, l)
        current = _lesson_audio_expected_map(lesson_data(m, l))
        # Solo se reportan como reutilizables los clips generados desde el texto actual.
        reusable = sorted(logical for logical, versioned in current.items() if versioned in existing)
    except Exception as exc:
        audit("system", "audio_storage_read_failed", f"{m}-{l}", type(exc).__name__)
        raise HTTPException(503, "No se pudo listar el almacenamiento de audio.")
    return JSONResponse({"module": m, "lesson": l, "clips": reusable, "storage": _r2_status()},
                        headers={"Cache-Control": "no-store"})

@app.post("/internal/audio-pipeline/reset-course")
def audio_pipeline_reset_course(request: Request):
    """One-time, authenticated reset of lesson audio and editorial overrides.

    Course JSON files remain the source of published content. This is only for
    an explicitly authorized course-wide replacement; it removes stored clips
    for all 100 lessons and clears database overrides so the deployed files win.
    """
    if not _audio_pipeline_authorized(request):
        raise HTTPException(404)
    deleted_lessons = 0
    try:
        for module in range(1, len(CURSO) + 1):
            for lesson in range(1, LESSONS_PER_MODULE + 1):
                _clear_lesson_audio(module, lesson)
                deleted_lessons += 1
        with get_db() as conn:
            conn.execute("DELETE FROM lesson_overrides")
        audit("system", "audio_course_reset", "all", f"clips cleared for {deleted_lessons} lessons")
    except Exception as exc:
        audit("system", "audio_course_reset_failed", "all", type(exc).__name__)
        raise HTTPException(503, "No se pudo completar el borrado de todos los audios.")
    return JSONResponse({"ok": True, "audio_lessons_cleared": deleted_lessons,
                         "overrides_cleared": True}, headers={"Cache-Control": "no-store"})

async def _store_pipeline_audio(request: Request, m: int, l: int, step: int, phrase: int | None):
    if not _audio_pipeline_authorized(request): raise HTTPException(404)
    data = lesson_data(m, l)
    if not data or not 1 <= step <= len(data.get("steps", [])):
        raise HTTPException(404, "Lección o paso no encontrado.")
    phrase_digest = ""
    supplied_digest = ""
    if phrase is not None:
        phrases = _lesson_audio_phrases(data["steps"][step - 1].get("say", ""))
        if not 1 <= phrase <= len(phrases): raise HTTPException(404, "Frase no encontrada.")
        phrase_digest = hashlib.sha256(phrases[phrase - 1].encode("utf-8")).hexdigest()
        supplied_digest = request.headers.get("x-audio-text-sha256", "").strip().lower()
        if supplied_digest and not hmac.compare_digest(supplied_digest, phrase_digest):
            raise HTTPException(409, "El texto de origen cambió; no se guardó este audio desactualizado.")
    content_length = request.headers.get("content-length", "")
    if content_length.isdigit() and int(content_length) > LESSON_AUDIO_MAX_BYTES:
        raise HTTPException(413, "El MP3 supera el límite de 20 MB.")
    chunks = []
    received = 0
    async for chunk in request.stream():
        received += len(chunk)
        if received > LESSON_AUDIO_MAX_BYTES:
            raise HTTPException(413, "El MP3 supera el límite de 20 MB.")
        chunks.append(chunk)
    raw = b"".join(chunks)
    is_mp3 = raw.startswith(b"ID3") or (len(raw) >= 2 and raw[0] == 0xFF and (raw[1] & 0xE0) == 0xE0)
    if not is_mp3: raise HTTPException(400, "El contenido recibido no parece ser un MP3 válido.")
    if phrase is None:
        filename = f"step{step:02d}.mp3"
    elif supplied_digest:
        filename = _lesson_audio_phrase_filename(step, phrase, phrases[phrase - 1])
    else:
        # Versiones antiguas de Actions solo pueden escribir en el espacio legacy,
        # que nunca se entrega al reproductor actual.
        filename = f"step{step:02d}_phrase{phrase:02d}.mp3"
    try:
        _save_lesson_audio(m, l, filename, raw)
    except Exception as exc:
        audit("system", "audio_storage_failed", f"{m}-{l}-{step}", type(exc).__name__)
        raise HTTPException(503, "No se pudo guardar el audio en el almacenamiento configurado.")
    return JSONResponse({"ok": True, "size_bytes": len(raw)}, headers={"Cache-Control": "no-store"})

@app.post("/internal/audio-pipeline/audio/{m}/{l}/{step}")
async def audio_pipeline_upload(request: Request, m: int, l: int, step: int):
    return await _store_pipeline_audio(request, m, l, step, None)

@app.post("/internal/audio-pipeline/audio/{m}/{l}/{step}/{phrase}")
async def audio_pipeline_upload_phrase(request: Request, m: int, l: int, step: int, phrase: int):
    return await _store_pipeline_audio(request, m, l, step, phrase)

@app.post("/internal/audio-pipeline/complete/{m}/{l}")
def audio_pipeline_complete(request: Request, m: int, l: int):
    if not _audio_pipeline_authorized(request): raise HTTPException(404)
    data = lesson_data(m, l)
    if not data: raise HTTPException(404, "Lección no encontrada.")
    expected = set(_lesson_audio_expected_map(data).values())
    try:
        existing = _list_lesson_audio(m, l)
        missing = sorted(name for name in expected if name not in existing)
        if missing:
            raise HTTPException(409, f"Faltan {len(missing)} clips de audio sincronizados; no se limpió la versión anterior.")
        _delete_lesson_audio(m, l, existing - expected)
    except HTTPException:
        raise
    except Exception as exc:
        audit("system", "audio_storage_verify_failed", f"{m}-{l}", type(exc).__name__)
        raise HTTPException(503, "No se pudo verificar el almacenamiento de audio.")
    return JSONResponse({"ok": True, "clips": len(expected)}, headers={"Cache-Control": "no-store"})

@app.get("/api/audio/preview/{step}/{phrase}")
def lesson_audio_preview(step: int, phrase: int):
    """Public sample: only the four narrated steps shown on /muestra."""
    data = lesson_data(1, 1)
    if not data or not 1 <= step <= min(4, len(data.get("steps", []))): raise HTTPException(404)
    phrases = _lesson_audio_phrases(data["steps"][step - 1].get("say", ""))
    if not 1 <= phrase <= len(phrases): raise HTTPException(404)
    filename = _lesson_audio_phrase_filename(step, phrase, phrases[phrase - 1])
    try:
        raw = _read_lesson_audio(1, 1, filename)
    except Exception as exc:
        audit("system", "audio_storage_read_failed", "1-1", type(exc).__name__)
        raise HTTPException(503, "No se pudo acceder al almacenamiento de audio.")
    if raw is None: raise HTTPException(404, "El audio de muestra aún no está disponible.")
    return Response(content=raw, media_type="audio/mpeg", headers={
        "Cache-Control": "no-store", "Content-Disposition": 'inline; filename="muestra-audio.mp3"'
    })

@app.get("/api/audio/{m}/{l}/{step}/{phrase}")
def lesson_audio_phrase(request: Request, m: int, l: int, step: int, phrase: int):
    """Entrega frases privadas a estudiantes con acceso activo; el preview público usa ruta limitada."""
    u = current_user(request)
    if not u or not is_active(u): raise HTTPException(403)
    data = lesson_data(m, l)
    if not data or not can_open(u, done_keys(u["id"]), m, l): raise HTTPException(404)
    if not 1 <= step <= len(data.get("steps", [])): raise HTTPException(404)
    phrases = _lesson_audio_phrases(data["steps"][step - 1].get("say", ""))
    if not 1 <= phrase <= len(phrases): raise HTTPException(404)
    filename = _lesson_audio_phrase_filename(step, phrase, phrases[phrase - 1])
    try:
        raw = _read_lesson_audio(m, l, filename)
    except Exception as exc:
        audit("system", "audio_storage_read_failed", f"{m}-{l}", type(exc).__name__)
        raise HTTPException(503, "No se pudo acceder al almacenamiento de audio.")
    if raw is None: raise HTTPException(404, "El audio de esta frase aún no está disponible.")
    return Response(content=raw, media_type="audio/mpeg", headers={
        "Cache-Control": "private, no-store", "Content-Disposition": 'inline; filename="audio-frase.mp3"'
    })

@app.get("/api/audio/{m}/{l}/{step}")
def lesson_audio(request: Request, m: int, l: int, step: int):
    """Entrega audio solo a estudiantes activos con acceso a esa lección."""
    u = current_user(request)
    if not u or not is_active(u): raise HTTPException(403)
    data = lesson_data(m, l)
    if not data or not can_open(u, done_keys(u["id"]), m, l): raise HTTPException(404)
    if not 1 <= step <= len(data.get("steps", [])): raise HTTPException(404)
    filename = f"step{step:02d}.mp3"
    try:
        raw = _read_lesson_audio(m, l, filename)
    except Exception as exc:
        audit("system", "audio_storage_read_failed", f"{m}-{l}", type(exc).__name__)
        raise HTTPException(503, "No se pudo acceder al almacenamiento de audio.")
    if raw is None: raise HTTPException(404, "El audio de esta clase aún no está disponible.")
    return Response(content=raw, media_type="audio/mpeg", headers={
        "Cache-Control": "private, no-store", "Content-Disposition": 'inline; filename="audio-clase.mp3"'
    })

@app.post("/api/posicion/{m}/{l}")
async def save_position(request: Request, m: int, l: int):
    u = current_user(request)
    if not u or not is_active(u) or not lesson_data(m, l) or not can_open(u, done_keys(u["id"]), m, l):
        raise HTTPException(403)
    try:
        b = await request.json()
        step, sent, reach = (max(0, min(int(b.get(k, 0)), 60)) for k in ("step", "sent", "reach"))
    except Exception:
        raise HTTPException(400)
    with get_db() as c:
        c.execute("INSERT OR REPLACE INTO lesson_pos VALUES(?,?,?,?,?,?,?)",
                  (u["id"], f"{m}-{l}", step, sent, reach, 1 if b.get("done") else 0, now()))
        c.commit()
    return {"ok": True}

@app.get("/api/examen/{m}/{l}")
def exam(request: Request, m: int, l: int):
    u = current_user(request)
    data = lesson_data(m, l)
    if not u or not is_active(u) or not data or not can_open(u, done_keys(u["id"]), m, l):
        raise HTTPException(403)
    qs = random.sample(data["questions"], min(EXAM_SIZE, len(data["questions"])))
    request.session[f"exam-{m}-{l}"] = [q["id"] for q in qs]
    out = [{"id": q["id"], "q": q["q"], "options": random.sample(q["options"], len(q["options"]))} for q in qs]
    return {"questions": out, "pass_pct": int(PASS_RATIO * 100)}

@app.post("/api/examen/{m}/{l}")
async def grade(request: Request, m: int, l: int):
    u = current_user(request)
    data = lesson_data(m, l)
    ids = request.session.get(f"exam-{m}-{l}")
    if not u or not is_active(u) or not data or not ids or not can_open(u, done_keys(u["id"]), m, l):
        raise HTTPException(403)
    answers = (await request.json()).get("answers", {})
    bank = {q["id"]: q for q in data["questions"]}
    review, ok = [], 0
    for qid in ids:
        q = bank[qid]
        good = answers.get(qid) == q["answer"]
        ok += good
        review.append({"id": qid, "correct": good, "explanation": q.get("explanation", "")})
    pct = round(ok / len(ids) * 100)
    passed = pct >= PASS_RATIO * 100
    with get_db() as c:
        # Historial completo de intentos (también los reprobados), para el panel.
        try:
            c.execute("INSERT INTO exam_attempts(user_id,key,score,passed,at) VALUES(?,?,?,?,?)",
                      (u["id"], f"{m}-{l}", pct, 1 if passed else 0, now()))
        except sqlite3.OperationalError:
            pass
        if passed:
            c.execute("INSERT OR REPLACE INTO progress(user_id,key,score,at) VALUES(?,?,?,?)", (u["id"], f"{m}-{l}", pct, now()))
        c.commit()
    request.session.pop(f"exam-{m}-{l}", None)
    return {"score": pct, "passed": passed, "review": review}


# ---------- programa de referidos ----------
@app.get("/referidos")
def referrals(request: Request):
    u, redir = gate(request)
    if redir: return redir
    # REGLA OBLIGATORIA (backend): el panel de referidos solo existe para quien
    # completó el 100 % del curso (certificado final emitido) o es administrador.
    # Sin eso, la URL se deniega aquí en el servidor, no solo en la interfaz.
    if not is_admin(u) and not course_complete(u):
        return RedirectResponse("/curso", 303)
    eligible = ref_eligible(u)
    code = u["ref_code"]
    stats, link = None, ""
    my_comms, my_payouts, clicks = [], [], 0
    wstate, wdeadline = ref_window_state(u)
    # Estadísticas reales siempre (también para quien aún no activa su enlace).
    with get_db() as c:
        reg = c.execute("SELECT COUNT(*) FROM users WHERE referred_by=?", (code,)).fetchone()[0] if code else 0
        act = c.execute("SELECT COUNT(*) FROM users WHERE referred_by=? AND sub_status IN ('active','on_trial')", (code,)).fetchone()[0] if code else 0
        rows = c.execute("SELECT status, COALESCE(SUM(amount),0) s FROM commissions WHERE referrer_id=? GROUP BY status", (u["id"],)).fetchall()
        clicks = c.execute("SELECT COUNT(*) FROM ref_clicks WHERE referrer_id=?", (u["id"],)).fetchone()[0] if code else 0
        my_comms = c.execute("""SELECT cm.*, rd.name AS referred_name FROM commissions cm
                                LEFT JOIN users rd ON rd.id=cm.referred_id
                                WHERE cm.referrer_id=? ORDER BY cm.id DESC LIMIT 25""", (u["id"],)).fetchall()
        my_payouts = c.execute("SELECT * FROM payout_requests WHERE user_id=? ORDER BY id DESC", (u["id"],)).fetchall()
    sums = {r["status"]: r["s"] for r in rows}
    # Saldo disponible para retirar = solo comisiones pendientes (las solicitadas ya están en curso de pago).
    stats = {"reg": reg, "act": act, "clicks": clicks,
             "conv": (round(reg * 100 / clicks) if clicks else 0),
             "pend": sums.get("pendiente", 0),
             "solicitada": sums.get("solicitada", 0),
             "paid": sums.get("pagada", 0), "rev": sums.get("reversada", 0)}
    if code:
        link = f"{public_base(request)}/?ref={code}"
    return render(request, "referidos.html", eligible=eligible, code=code, stats=stats, link=link,
                  wstate=wstate, wdeadline=wdeadline, alumni_active=alumni_active(u),
                  alumni_until=u["alumni_until"], approved=len(done_keys(u["id"])),
                  total=len(CURSO) * LESSONS_PER_MODULE, alumni_ok=bool(STRIPE_ALUMNI_PRICE),
                  my_comms=my_comms, my_payouts=my_payouts, ref_min_cents=int(float(REF_MIN) * 100),
                  ref_min=REF_MIN)

PAYOUT_METHODS = ("paypal", "binance_usdt")
PAYOUT_NETWORKS = ("BEP20", "ERC20", "TRC20", "Solana")

@app.post("/referidos/retiro")
def request_payout(request: Request, amount: str = Form(...), method: str = Form("paypal"),
                   account: str = Form(...), network: str = Form("")):
    """El afiliado solicita el retiro de su saldo pendiente (mínimo REF_MIN)
    eligiendo método (PayPal o Binance USDT) y la cuenta destino.
    Las comisiones solicitadas pasan a 'solicitada' y dejan de estar disponibles."""
    u, redir = gate(request)
    if redir: return redir
    if not is_admin(u) and not course_complete(u):
        raise HTTPException(403)
    if not ref_eligible(u):
        return RedirectResponse("/referidos", 303)
    method = method.strip().lower()
    account = account.strip()
    network = network.strip()
    if method not in PAYOUT_METHODS:
        raise HTTPException(400, "Elige un método de retiro: PayPal o Binance (USDT).")
    if len(account) < 5 or len(account) > 200:
        raise HTTPException(400, "Escribe la cuenta destino (correo PayPal, dirección USDT o datos bancarios).")
    if method == "paypal" and "@" not in account:
        raise HTTPException(400, "Para PayPal escribe el correo de tu cuenta PayPal.")
    if method == "binance_usdt":
        if network not in PAYOUT_NETWORKS:
            raise HTTPException(400, "Para Binance USDT elige la red: BEP20, ERC20, TRC20 o Solana.")
        if len(account) < 10:
            raise HTTPException(400, "La dirección USDT parece demasiado corta. Revísala.")
    else:
        network = ""
    try:
        cents = int(round(float(amount) * 100))
    except (TypeError, ValueError):
        raise HTTPException(400, "Monto no válido.")
    min_cents = int(float(REF_MIN) * 100)
    with get_db() as c:
        # BEGIN IMMEDIATE: dos solicitudes simultáneas no pueden gastar el
        # mismo saldo dos veces (la segunda espera o falla la transacción).
        c.execute("BEGIN IMMEDIATE")
        pending = c.execute("SELECT COALESCE(SUM(amount),0) FROM commissions WHERE referrer_id=? AND status='pendiente'", (u["id"],)).fetchone()[0]
        if cents < min_cents or cents <= 0:
            raise HTTPException(400, f"El retiro mínimo es {REF_MIN} USD.")
        if cents > pending:
            raise HTTPException(400, "El monto supera tu saldo pendiente.")
        cur = c.execute("INSERT INTO payout_requests(user_id,amount,currency,status,method,account,network,created) VALUES(?,?,?,'pendiente',?,?,?,?)",
                        (u["id"], cents, "USD", method, account, network or None, now()))
        pid = cur.lastrowid
        remaining = cents
        for row in c.execute("SELECT id,amount FROM commissions WHERE referrer_id=? AND status='pendiente' ORDER BY id", (u["id"],)).fetchall():
            if remaining <= 0: break
            c.execute("UPDATE commissions SET status='solicitada', updated_at=? WHERE id=?", (now(), row["id"]))
            remaining -= row["amount"]
    # Aviso inmediato al responsable para que procese el pago manual.
    send_owner_email(
        f"[Aula de Finanzas] Nuevo retiro solicitado: {cents / 100:.2f} USD",
        f"Un estudiante solicitó el retiro de sus comisiones.\n\n"
        f"Estudiante: {u['name']} ({u['email']})\n"
        f"Monto: {cents / 100:.2f} USD\n"
        f"Método: {method}" + (f" · Red: {network}" if network else "") + f"\n"
        f"Cuenta destino: {account}\n"
        f"ID de solicitud: {pid}\n\n"
        f"Procesa el pago manual en: {public_base(request)}/admin/panel#retiros\n")
    return RedirectResponse("/referidos", 303)

@app.post("/referidos/activar")
def activate_referral(request: Request):
    u, redir = gate(request)
    if redir: return redir
    if (is_admin(u) or course_complete(u)) and not u["ref_code"]:
        ensure_ref_code(u)
    return RedirectResponse("/referidos", 303)

@app.get("/referidos/herramientas")
def tools(request: Request):
    u, redir = gate(request)
    if redir: return redir
    # Misma regla del 100 % en backend: sin curso completo no hay herramientas.
    if not is_admin(u) and not course_complete(u):
        raise HTTPException(403)
    if not ref_eligible(u) or not u["ref_code"]:
        return RedirectResponse("/referidos", 303)
    ensure_ref_code(u)
    images = sorted(p.stem for p in ADS.glob("*.png")) if ADS.exists() else []
    return render(request, "herramientas.html", images=images, code=u["ref_code"],
                  link=f"{public_base(request)}/?ref={u['ref_code']}")

@app.get("/referidos/imagen/{name}.png")
def referral_image(request: Request, name: str):
    u = current_user(request)
    if not u or not ref_eligible(u) or not u["ref_code"]:
        raise HTTPException(403)
    if Image is None: raise HTTPException(500, "Pillow no instalado")
    base = ADS / f"{name}.png"
    if not base.exists() or not name.replace("_", "").isalnum(): raise HTTPException(404)
    try:
        img = Image.open(base).convert("RGBA")
    except Exception:
        raise HTTPException(500)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    W, H = img.size
    banner_h = max(160, H // 6)
    draw.rectangle([0, H - banner_h, W, H], fill=(20, 30, 40, 215))
    draw.rectangle([0, H - banner_h, W, H - banner_h + 4], fill=(242, 193, 78, 255))
    def font(path, size):
        try: return ImageFont.truetype(str(FONTS / path), size)
        except Exception: return ImageFont.load_default()
    f_label = font("DejaVuSans.ttf", max(22, W // 40))
    f_code = font("DejaVuSans-Bold.ttf", max(60, W // 14))
    f_link = font("DejaVuSans.ttf", max(24, W // 36))
    code = u["ref_code"]
    link = f"{public_base(request)}/?ref={code}"
    pad = max(30, W // 30)
    y = H - banner_h + 18
    draw.text((pad, y), "ESTUDIANTE VERIFICADO", font=f_label, fill=(242, 193, 78, 255))
    draw.text((pad, y + 32), code, font=f_code, fill=(255, 255, 255, 255))
    draw.text((pad, y + 32 + f_code.size + 14), "Comparte tu enlace:", font=f_label, fill=(200, 206, 212, 255))
    draw.text((pad, y + 32 + f_code.size + 44), link, font=f_link, fill=(255, 255, 255, 255))
    out = Image.alpha_composite(img, overlay).convert("RGB")
    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=True)
    return Response(content=buf.getvalue(), media_type="image/png",
                    headers={"Cache-Control": "no-store"})


# ---------- certificados ----------
@app.get("/certificado/{scope}")
def certificate(request: Request, scope: str):
    u, redir = gate(request)
    if redir: return redir
    done = done_keys(u["id"])
    if scope == "final":
        ok = all(module_done(done, m["n"]) for m in CURSO); title = "Curso completo de Finanzas"
    elif scope.isdigit() and 1 <= int(scope) <= len(CURSO):
        ok = module_done(done, int(scope)); title = f"Módulo {scope}: {CURSO[int(scope)-1]['title']}"
    else: raise HTTPException(404)
    if not ok: return RedirectResponse("/curso", 303)
    with get_db() as c:
        r = c.execute("SELECT * FROM certs WHERE user_id=? AND scope=?", (u["id"], scope)).fetchone()
        if not r:
            code = None
            for _ in range(8):
                candidate = secrets.token_hex(6).upper()
                try:
                    c.execute("INSERT INTO certs VALUES(?,?,?,?,?)", (candidate, u["id"], scope, u["name"], now()))
                    code = candidate
                    break
                except sqlite3.IntegrityError:
                    continue
            if code is None: raise HTTPException(500, "No se pudo emitir el certificado. Intenta de nuevo.")
            # Al emitir el certificado FINAL por primera vez: marcar curso completo,
            # abrir la ventana gratuita de 30 dias para referir y activar el codigo.
            if scope == "final" and not u["course_completed_at"]:
                deadline = (datetime.now(timezone.utc) + timedelta(days=REF_WINDOW_DAYS)).isoformat(timespec="seconds")
                refcode = u["ref_code"] or make_ref_code(u["id"])
                c.execute("UPDATE users SET course_completed_at=?, ref_window_until=?, ref_code=? WHERE id=?",
                          (now(), deadline, refcode, u["id"]))
            c.commit()
            r = c.execute("SELECT * FROM certs WHERE code=?", (code,)).fetchone()
    return render(request, "certificado.html", cert=r, title=title, verify=f"{public_base(request)}/verificar/{r['code']}")

@app.get("/certificado/{scope}/pdf")
def certificate_pdf(request: Request, scope: str):
    """Descarga del certificado en PDF (generado en el servidor con Pillow)."""
    u, redir = gate(request)
    if redir: return redir
    if Image is None: raise HTTPException(500, "Pillow no instalado")
    with get_db() as c:
        r = c.execute("SELECT * FROM certs WHERE user_id=? AND scope=?", (u["id"], scope)).fetchone()
    if not r: raise HTTPException(404, "Certificado no encontrado.")
    title = "Curso completo de Finanzas" if scope == "final" else (
        f"Módulo {scope}: {CURSO[int(scope)-1]['title']}" if scope.isdigit() and 1 <= int(scope) <= len(CURSO) else "Certificado")
    W, H = 1754, 1240
    img = Image.new("RGB", (W, H), (7, 13, 26))
    d = ImageDraw.Draw(img)
    gold = (198, 155, 69)
    d.rectangle([40, 40, W - 40, H - 40], outline=gold, width=6)
    d.rectangle([64, 64, W - 64, H - 64], outline=gold, width=2)
    def font(size, bold=False):
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        try: return ImageFont.truetype(str(FONTS / name), size)
        except Exception: return ImageFont.load_default()
    def centered(text, y, fnt, fill):
        bbox = d.textbbox((0, 0), text, font=fnt)
        d.text(((W - (bbox[2] - bbox[0])) // 2, y), text, font=fnt, fill=fill)
    cream = (245, 239, 226)
    centered("AULA DE FINANZAS", 180, font(54, True), gold)
    centered("Certificado de finalización", 270, font(40), cream)
    centered("Se certifica que", 400, font(36), (154, 167, 189))
    centered(r["name"][:60], 470, font(72, True), cream)
    centered("completó y aprobó:", 590, font(36), (154, 167, 189))
    centered(title[:70], 650, font(46, True), gold)
    centered(f"Emitido el {r['issued'][:10]}  ·  Código {r['code']}", 800, font(34), cream)
    centered(f"{public_base(request)}/verificar/{r['code']}", 860, font(30), (154, 167, 189))
    centered("Documento educativo verificable. No es un título oficial.", 1020, font(26), (154, 167, 189))
    buf = io.BytesIO()
    img.save(buf, format="PDF", resolution=150.0)
    return Response(content=buf.getvalue(), media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="certificado-{r["code"]}.pdf"'})


# ---------- panel de administracion ----------
def _month_series(c, table, col, where="1=1", months=6):
    """Serie mensual real (últimos `months` meses) para los gráficos del panel."""
    out = []
    now_dt = datetime.now(timezone.utc)
    starts = []
    y, mo = now_dt.year, now_dt.month
    for _ in range(months):
        starts.append(datetime(y, mo, 1, tzinfo=timezone.utc))
        mo -= 1
        if mo == 0:
            mo, y = 12, y - 1
    starts.reverse()
    for idx, start in enumerate(starts):
        nxt = starts[idx + 1] if idx + 1 < len(starts) else (
            datetime(start.year + (1 if start.month == 12 else 0), 1 if start.month == 12 else start.month + 1, 1, tzinfo=timezone.utc))
        n = c.execute(f"SELECT COUNT(*) FROM {table} WHERE {where} AND {col} >= ? AND {col} < ?",
                      (start.isoformat(timespec="seconds"), nxt.isoformat(timespec="seconds"))).fetchone()[0]
        out.append({"label": start.strftime("%Y-%m"), "value": n})
    return out

@app.get("/admin/panel")
def admin_panel(request: Request):
    u = current_user(request)
    if not admin_only(u): return RedirectResponse("/curso", 303)
    q = (request.query_params.get("q") or "").strip()
    status_f = (request.query_params.get("estado") or "").strip()
    with get_db() as c:
        sql = """SELECT id,name,email,country,sub_status,ends_at,alumni_until,course_completed_at,
                        ref_window_until,ref_code,referred_by,created,admin_suspended FROM users WHERE 1=1"""
        params = []
        if q:
            sql += " AND (name LIKE ? OR email LIKE ? OR country LIKE ?)"
            params += [f"%{q}%"] * 3
        if status_f == "suspendidos":
            sql += " AND admin_suspended=1"
        elif status_f == "activos":
            sql += " AND sub_status IN ('active','on_trial') AND admin_suspended=0"
        elif status_f == "graduados":
            sql += " AND course_completed_at IS NOT NULL"
        elif status_f == "sin_suscripcion":
            sql += " AND sub_status NOT IN ('active','on_trial') AND admin_suspended=0"
        sql += " ORDER BY id DESC LIMIT 500"
        users = c.execute(sql, params).fetchall()
        comms = c.execute("""SELECT cm.*, ru.name AS ref_name, rd.name AS referred_name
                             FROM commissions cm LEFT JOIN users ru ON ru.id=cm.referrer_id
                             LEFT JOIN users rd ON rd.id=cm.referred_id ORDER BY cm.created DESC LIMIT 300""").fetchall()
        certs = c.execute("SELECT ce.*, us.name AS user_name FROM certs ce LEFT JOIN users us ON us.id=ce.user_id ORDER BY ce.issued DESC LIMIT 300").fetchall()
        payouts = c.execute("""SELECT p.*, us.name AS user_name, us.email AS user_email FROM payout_requests p
                               LEFT JOIN users us ON us.id=p.user_id ORDER BY p.id DESC""").fetchall()
        affiliates = c.execute("""SELECT us.id, us.name, us.email, us.ref_code,
            (SELECT COUNT(*) FROM ref_clicks rc WHERE rc.referrer_id=us.id) AS clicks,
            (SELECT COUNT(*) FROM users r WHERE r.referred_by=us.ref_code) AS regs,
            (SELECT COUNT(*) FROM commissions cm WHERE cm.referrer_id=us.id AND cm.status!='reversada') AS convs,
            (SELECT COALESCE(SUM(amount),0) FROM commissions cm WHERE cm.referrer_id=us.id AND cm.status='pendiente') AS pend,
            (SELECT COALESCE(SUM(amount),0) FROM commissions cm WHERE cm.referrer_id=us.id AND cm.status='pagada') AS paid
            FROM users us WHERE us.ref_code IS NOT NULL ORDER BY us.id DESC""").fetchall()
        audit_rows = c.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT 30").fetchall()
        recent_payments = c.execute("""SELECT p.*, us.name AS user_name, us.email AS user_email FROM payments p
                                       LEFT JOIN users us ON us.id=p.user_id ORDER BY p.id DESC LIMIT 20""").fetchall()
        support_threads = c.execute("""SELECT t.*,us.name AS user_name,us.email AS user_email,
            (SELECT body FROM support_messages sm WHERE sm.thread_id=t.id ORDER BY sm.id DESC LIMIT 1) AS last_body,
            (SELECT sender_role FROM support_messages sm WHERE sm.thread_id=t.id ORDER BY sm.id DESC LIMIT 1) AS last_sender,
            (SELECT COUNT(*) FROM support_messages sm WHERE sm.thread_id=t.id AND sm.sender_role='student' AND sm.read_at IS NULL) AS unread
            FROM support_threads t JOIN users us ON us.id=t.user_id
            ORDER BY unread DESC,t.updated_at DESC LIMIT 100""").fetchall()
        since30 = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat(timespec="seconds")
        stats = {
            "users": c.execute("SELECT COUNT(*) FROM users").fetchone()[0],
            "new30": c.execute("SELECT COUNT(*) FROM users WHERE created>=?", (since30,)).fetchone()[0],
            "suspended": c.execute("SELECT COUNT(*) FROM users WHERE admin_suspended=1").fetchone()[0],
            "active": c.execute("SELECT COUNT(*) FROM users WHERE sub_status IN ('active','on_trial') AND admin_suspended=0").fetchone()[0],
            "alumni": c.execute("SELECT COUNT(*) FROM users WHERE alumni_until IS NOT NULL AND alumni_until>?", (now(),)).fetchone()[0],
            "graduated": c.execute("SELECT COUNT(*) FROM users WHERE course_completed_at IS NOT NULL").fetchone()[0],
            "certs": c.execute("SELECT COUNT(*) FROM certs").fetchone()[0],
            "refs": c.execute("SELECT COUNT(*) FROM users WHERE referred_by IS NOT NULL").fetchone()[0],
            "income": c.execute("SELECT COALESCE(SUM(amount),0) FROM payments WHERE status='pagado'").fetchone()[0],
            "payments": c.execute("SELECT COUNT(*) FROM payments WHERE status='pagado'").fetchone()[0],
            "pend": c.execute("SELECT COALESCE(SUM(amount),0) FROM commissions WHERE status='pendiente'").fetchone()[0],
            "solicitada": c.execute("SELECT COALESCE(SUM(amount),0) FROM commissions WHERE status='solicitada'").fetchone()[0],
            "paid": c.execute("SELECT COALESCE(SUM(amount),0) FROM commissions WHERE status='pagada'").fetchone()[0],
            "payouts_pending": c.execute("SELECT COUNT(*) FROM payout_requests WHERE status='pendiente'").fetchone()[0],
        }
        charts = {
            "registros": _month_series(c, "users", "created"),
            "pagos": _month_series(c, "payments", "created", "status='pagado'"),
            "comisiones": _month_series(c, "commissions", "created", "status!='reversada'"),
            "certificados": _month_series(c, "certs", "issued"),
        }
        published_lessons = sum(1 for m in CURSO for i in range(1, LESSONS_PER_MODULE + 1) if lesson_data(m["n"], i))
    return render(request, "admin_panel.html", users=users, comms=comms, certs=certs, stats=stats,
                  charts=charts, payouts=payouts, affiliates=affiliates, audit_rows=audit_rows,
                  q=q, status_f=status_f, modules_count=len(CURSO), public_base_hint=public_base(request),
                  owner_notify=OWNER_NOTIFY, diagnostics=config_diagnostics(request),
                  recent_payments=recent_payments, support_threads=support_threads,
                  stripe_test=request.session.pop("stripe_test", None),
                  lessons_total=len(CURSO) * LESSONS_PER_MODULE, lessons_published=published_lessons)

@app.post("/admin/stripe/probar")
def admin_stripe_test(request: Request):
    """Prueba real de conexión con Stripe: valida la clave, su modo (test/live)
    y que los precios configurados existan en ese mismo modo. El resultado se
    muestra una vez en el panel admin."""
    u = current_user(request)
    if not admin_only(u): raise HTTPException(403)
    ok, msg = False, ""
    if not STRIPE_READY:
        msg = "Faltan variables de Stripe (STRIPE_SECRET_KEY, STRIPE_PRICE_ID, STRIPE_WEBHOOK_SECRET)."
    else:
        h = {"Authorization": f"Bearer {STRIPE_KEY}"}
        modo = "prueba (test)" if STRIPE_KEY.startswith("sk_test_") else ("live" if STRIPE_KEY.startswith("sk_live_") else "desconocido")
        try:
            r = httpx.get("https://api.stripe.com/v1/balance", headers=h, timeout=20)
            r.raise_for_status()
            msg = f"Clave válida ({modo})."
            for name, pid in (("STRIPE_PRICE_ID", STRIPE_PRICE), ("STRIPE_ALUMNI_PRICE_ID", STRIPE_ALUMNI_PRICE)):
                if not pid:
                    continue
                r2 = httpx.get(f"https://api.stripe.com/v1/prices/{pid}", headers=h, timeout=20)
                if r2.status_code == 404:
                    msg += f" PERO {name} '{pid}' no existe en modo {modo}: crea el precio en el mismo modo que la clave."
                    ok = False
                    break
                r2.raise_for_status()
                p2 = r2.json()
                amt = (p2.get("unit_amount") or 0) / 100
                interval = (p2.get("recurring") or {}).get("interval", "")
                if not interval:
                    msg += f" PERO {name} es un precio de pago único, no recurrente: Stripe exige precio mensual para suscripciones. Recrea el precio como Recurrente."
                    ok = False
                    break
                msg += f" {name}: {amt:g} {str(p2.get('currency') or '').upper()} {interval}."
                ok = True
        except httpx.HTTPError as e:
            detail = ""
            try:
                detail = e.response.json().get("error", {}).get("message", "") if e.response is not None else ""
            except Exception:
                pass
            msg = f"No se pudo conectar con Stripe: {detail or type(e).__name__}. Revisa STRIPE_SECRET_KEY."
    audit(u["email"], "probar_stripe", "", msg[:200])
    request.session["stripe_test"] = {"ok": ok, "msg": msg}
    return RedirectResponse("/admin/panel#pagos", 303)

@app.get("/admin/usuario/{uid}")
def admin_user_detail(request: Request, uid: int):
    u = current_user(request)
    if not admin_only(u): return RedirectResponse("/curso", 303)
    with get_db() as c:
        target = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
        if not target: raise HTTPException(404, "Usuario no encontrado.")
        done = {r["key"] for r in c.execute("SELECT key FROM progress WHERE user_id=?", (uid,))}
        attempts = c.execute("SELECT * FROM exam_attempts WHERE user_id=? ORDER BY id DESC LIMIT 30", (uid,)).fetchall()
        certs = c.execute("SELECT * FROM certs WHERE user_id=? ORDER BY issued DESC", (uid,)).fetchall()
        payments = c.execute("SELECT * FROM payments WHERE user_id=? ORDER BY id DESC", (uid,)).fetchall()
        comms_ref = c.execute("SELECT * FROM commissions WHERE referrer_id=? ORDER BY id DESC", (uid,)).fetchall()
        comms_referred = c.execute("SELECT * FROM commissions WHERE referred_id=? ORDER BY id DESC", (uid,)).fetchall()
        payouts = c.execute("SELECT * FROM payout_requests WHERE user_id=? ORDER BY id DESC", (uid,)).fetchall()
    total = len(CURSO) * LESSONS_PER_MODULE
    mods = [{**m, "count": sum(1 for i in range(1, LESSONS_PER_MODULE + 1) if f"{m['n']}-{i}" in done)} for m in CURSO]
    test_access_allowed = (bool(TEST_STUDENT_EMAIL) and target["email"].strip().lower() == TEST_STUDENT_EMAIL
                           and not is_admin(target))
    has_2fa = bool(target["totp_enabled"])
    return render(request, "admin_usuario.html", target=target, mods=mods, approved=len(done), total=total,
                  test_access_allowed=test_access_allowed, has_2fa=has_2fa, n=LESSONS_PER_MODULE,
                  attempts=attempts, certs=certs, payments=payments, comms_ref=comms_ref,
                  comms_referred=comms_referred, payouts=payouts)

def _csv_cell(v):
    """Neutraliza inyección de fórmulas al abrir el CSV en Excel/Sheets
    (celdas que empiezan con = + - @ o tabuladores se guardan como texto)."""
    if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + v
    return v

def _csv_response(filename, rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    for r in rows:
        w.writerow([_csv_cell(x) for x in r])
    return Response(content=buf.getvalue().encode("utf-8-sig"), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})

@app.get("/admin/exportar/{kind}.csv")
def admin_export(request: Request, kind: str):
    u = current_user(request)
    if not admin_only(u): raise HTTPException(403)
    with get_db() as c:
        if kind == "usuarios":
            rows = [["id", "nombre", "correo", "pais", "suscripcion", "alumni_hasta", "graduado", "codigo_ref", "referido_por", "suspendido", "creado"]]
            for r in c.execute("SELECT id,name,email,country,sub_status,alumni_until,course_completed_at,ref_code,referred_by,admin_suspended,created FROM users ORDER BY id"):
                rows.append(list(r))
        elif kind == "comisiones":
            rows = [["id", "referidor_id", "referido_id", "invoice_id", "monto_centavos", "moneda", "estado", "creada"]]
            for r in c.execute("SELECT id,referrer_id,referred_id,invoice_id,amount,currency,status,created FROM commissions ORDER BY id"):
                rows.append(list(r))
        elif kind == "pagos":
            rows = [["id", "usuario_id", "invoice_id", "suscripcion_id", "tipo", "monto_centavos", "moneda", "estado", "creado"]]
            for r in c.execute("SELECT id,user_id,invoice_id,subscription_id,kind,amount,currency,status,created FROM payments ORDER BY id"):
                rows.append(list(r))
        elif kind == "retiros":
            rows = [["id", "usuario_id", "monto_centavos", "moneda", "estado", "metodo", "cuenta_destino", "red", "creado", "procesado"]]
            for r in c.execute("SELECT id,user_id,amount,currency,status,method,account,network,created,processed_at FROM payout_requests ORDER BY id"):
                rows.append(list(r))
        else:
            raise HTTPException(404)
    audit(u["email"], f"exportar_{kind}", kind)
    return _csv_response(f"aula-finanzas-{kind}.csv", rows)

@app.post("/admin/retiro/{pid}/pagar")
def admin_pay_payout(request: Request, pid: int, note: str = Form("")):
    u = current_user(request)
    if not admin_only(u): raise HTTPException(403)
    with get_db() as c:
        c.execute("BEGIN IMMEDIATE")
        p = c.execute("SELECT * FROM payout_requests WHERE id=?", (pid,)).fetchone()
        if not p or p["status"] != "pendiente": raise HTTPException(400, "Solicitud no disponible.")
        remaining = p["amount"]
        for row in c.execute("SELECT id,amount FROM commissions WHERE referrer_id=? AND status='solicitada' ORDER BY id", (p["user_id"],)).fetchall():
            if remaining <= 0: break
            c.execute("UPDATE commissions SET status='pagada', paid_at=?, updated_at=? WHERE id=?", (now(), now(), row["id"]))
            remaining -= row["amount"]
        ref = note.strip()[:200] or None
        c.execute("UPDATE payout_requests SET status='pagada', processed_at=?, processed_by=?, note=? WHERE id=?", (now(), u["email"], ref, pid))
    audit(u["email"], "pagar_retiro", pid, f"usuario {p['user_id']} monto {p['amount']} referencia {ref or '-'}")
    return RedirectResponse("/admin/panel#retiros", 303)

@app.post("/admin/retiro/{pid}/rechazar")
def admin_reject_payout(request: Request, pid: int, note: str = Form("")):
    u = current_user(request)
    if not admin_only(u): raise HTTPException(403)
    with get_db() as c:
        c.execute("BEGIN IMMEDIATE")
        p = c.execute("SELECT * FROM payout_requests WHERE id=?", (pid,)).fetchone()
        if not p or p["status"] != "pendiente": raise HTTPException(400, "Solicitud no disponible.")
        c.execute("UPDATE commissions SET status='pendiente', updated_at=? WHERE referrer_id=? AND status='solicitada'", (now(), p["user_id"]))
        ref = note.strip()[:200] or None
        c.execute("UPDATE payout_requests SET status='rechazada', processed_at=?, processed_by=?, note=? WHERE id=?", (now(), u["email"], ref, pid))
    audit(u["email"], "rechazar_retiro", pid, f"usuario {p['user_id']} motivo {ref or '-'}")
    return RedirectResponse("/admin/panel#retiros", 303)

@app.post("/admin/comision/{cid}/pagar")
def admin_pay_commission(request: Request, cid: int):
    u = current_user(request)
    if not admin_only(u): raise HTTPException(403)
    with get_db() as c:
        c.execute("UPDATE commissions SET status='pagada', paid_at=?, updated_at=? WHERE id=? AND status='pendiente'", (now(), now(), cid))
        c.commit()
    audit(u["email"], "pagar_comision", cid)
    return RedirectResponse("/admin/panel#comisiones", 303)

@app.post("/admin/usuario/{uid}/suspender")
def admin_toggle_user_suspension(request: Request, uid: int):
    admin = current_user(request)
    if not is_admin(admin): raise HTTPException(403)
    if admin["id"] == uid: raise HTTPException(400, "No puedes suspender tu propia cuenta.")
    with get_db() as c:
        row = c.execute("SELECT admin_suspended FROM users WHERE id=?", (uid,)).fetchone()
        if not row: raise HTTPException(404, "Usuario no encontrado.")
        c.execute("UPDATE users SET admin_suspended=? WHERE id=?", (0 if row["admin_suspended"] else 1, uid))
    audit(admin["email"], "reactivar_usuario" if row["admin_suspended"] else "suspender_usuario", uid)
    return RedirectResponse("/admin/panel#usuarios", 303)

@app.post("/admin/usuario/{uid}/acceso-prueba")
def admin_set_test_student_access(request: Request, uid: int, enabled: str = Form(...)):
    admin = current_user(request)
    if not is_admin(admin): raise HTTPException(403)
    if enabled not in {"0", "1"}: raise HTTPException(400, "Estado de acceso inválido.")
    with get_db() as c:
        target = c.execute("SELECT id,email,admin_suspended FROM users WHERE id=?", (uid,)).fetchone()
        if not target: raise HTTPException(404, "Usuario no encontrado.")
        if not TEST_STUDENT_EMAIL or target["email"].strip().lower() != TEST_STUDENT_EMAIL or is_admin(target):
            raise HTTPException(403, "Solo se puede administrar la cuenta de estudiante de pruebas configurada.")
        if enabled == "1" and target["admin_suspended"]:
            raise HTTPException(400, "Reactiva la cuenta antes de dar acceso de prueba.")
        c.execute("UPDATE users SET test_access=? WHERE id=?", (int(enabled), uid))
    audit(admin["email"], "habilitar_acceso_estudiante_prueba" if enabled == "1" else "revocar_acceso_estudiante_prueba", uid, TEST_STUDENT_EMAIL)
    return RedirectResponse(f"/admin/usuario/{uid}", 303)

@app.post("/admin/usuario/{uid}/2fa-quitar")
def admin_clear_2fa(request: Request, uid: int):
    """Desactiva la verificación en dos pasos de una cuenta (recuperación
    cuando la persona perdió su dispositivo autenticador)."""
    admin = current_user(request)
    if not is_admin(admin): raise HTTPException(403)
    if admin["id"] == uid: raise HTTPException(400, "Usa la opción de tu perfil para desactivar tu propia 2FA.")
    with get_db() as c:
        row = c.execute("SELECT id FROM users WHERE id=? AND totp_enabled=1", (uid,)).fetchone()
        if not row: raise HTTPException(400, "Esa cuenta no tiene la verificación en dos pasos activa.")
        c.execute("UPDATE users SET totp_enabled=0, totp_secret=NULL WHERE id=?", (uid,))
    audit(admin["email"], "deshabilitar_2fa_admin", uid)
    return RedirectResponse(f"/admin/usuario/{uid}", 303)


# ---------- gestión educativa (contenido de lecciones) ----------
@app.get("/admin/contenido")
def admin_content(request: Request):
    u = current_user(request)
    if not admin_only(u): return RedirectResponse("/curso", 303)
    with get_db() as c:
        ovs = {r["key"]: dict(r) for r in c.execute("SELECT key,data_json,published,updated_at FROM lesson_overrides")}
    mods = []
    for m in CURSO:
        lessons = []
        for i in range(1, LESSONS_PER_MODULE + 1):
            key = f"{m['n']}-{i}"
            ov = ovs.get(key)
            has_file = (BASE / "content" / f"m{m['n']:02d}" / f"l{i:02d}.json").exists()
            published = ov["published"] if ov else int(has_file)
            lessons.append({"i": i, "title": m["lessons"][i - 1] if i <= len(m["lessons"]) else f"Clase {i}",
                            "has_file": has_file, "has_override": bool(ov and ov["data_json"]),
                            "published": published})
        mods.append({**m, "lessons_list": lessons})
    return render(request, "admin_contenido.html", mods=mods)

def _lesson_admin_guard(request, m, l):
    u = current_user(request)
    if not admin_only(u): raise HTTPException(403)
    if not (1 <= int(m) <= len(CURSO) and 1 <= int(l) <= LESSONS_PER_MODULE): raise HTTPException(404)
    return u

@app.get("/admin/contenido/{m}/{l}")
def admin_lesson_edit(request: Request, m: int, l: int):
    u = current_user(request)
    if not admin_only(u): return RedirectResponse("/curso", 303)
    if not (1 <= m <= len(CURSO) and 1 <= l <= LESSONS_PER_MODULE): raise HTTPException(404)
    with get_db() as c:
        ov = c.execute("SELECT data_json,published FROM lesson_overrides WHERE key=?", (f"{m}-{l}",)).fetchone()
    current = lesson_data(m, l)
    raw = ov["data_json"] if ov and ov["data_json"] else json.dumps(current, ensure_ascii=False, indent=1) if current else ""
    return render(request, "admin_leccion.html", m=m, l=l, mod=CURSO[m - 1], raw=raw,
                  published=ov["published"] if ov else 1, has_override=bool(ov and ov["data_json"]),
                  audio_status=request.query_params.get("audio", ""))

@app.post("/admin/contenido/{m}/{l}")
def admin_lesson_save(request: Request, m: int, l: int, content_json: str = Form(...)):
    u = _lesson_admin_guard(request, m, l)
    try:
        data = json.loads(content_json)
        if not isinstance(data, dict) or not isinstance(data.get("steps"), list) or not data["steps"]:
            raise ValueError
        for s in data["steps"]:
            if not isinstance(s, dict) or not str(s.get("say", "")).strip(): raise ValueError
        qs = data.get("questions", [])
        if not isinstance(qs, list): raise ValueError
        for q in qs:
            if not isinstance(q, dict) or "id" not in q or "q" not in q or "answer" not in q or not isinstance(q.get("options"), list):
                raise ValueError
    except (ValueError, json.JSONDecodeError):
        raise HTTPException(400, "JSON no válido: requiere steps con texto 'say' y questions con id/q/options/answer.")
    with get_db() as c:
        c.execute("""INSERT INTO lesson_overrides(key,data_json,published,updated_at,updated_by) VALUES(?,?,1,?,?)
                     ON CONFLICT(key) DO UPDATE SET data_json=excluded.data_json, published=1,
                     updated_at=excluded.updated_at, updated_by=excluded.updated_by""",
                  (f"{m}-{l}", json.dumps(data, ensure_ascii=False), now(), u["email"]))
    audit(u["email"], "editar_leccion", f"{m}-{l}")
    queued = _queue_lesson_audio(m, l)
    return RedirectResponse(f"/admin/contenido/{m}/{l}?audio={'encolado' if queued else 'pendiente'}", 303)

@app.post("/admin/contenido/{m}/{l}/publicar")
def admin_lesson_toggle(request: Request, m: int, l: int):
    u = _lesson_admin_guard(request, m, l)
    with get_db() as c:
        ov = c.execute("SELECT published FROM lesson_overrides WHERE key=?", (f"{m}-{l}",)).fetchone()
        new_pub = 0 if (ov and ov["published"]) else 1
        c.execute("""INSERT INTO lesson_overrides(key,published,updated_at,updated_by) VALUES(?,?,?,?)
                     ON CONFLICT(key) DO UPDATE SET published=excluded.published, updated_at=excluded.updated_at, updated_by=excluded.updated_by""",
                  (f"{m}-{l}", new_pub, now(), u["email"]))
    audit(u["email"], "publicar_leccion" if new_pub else "despublicar_leccion", f"{m}-{l}")
    queued = _queue_lesson_audio(m, l) if new_pub else False
    return RedirectResponse(f"/admin/contenido/{m}/{l}?audio={'encolado' if queued else 'pendiente'}", 303)

@app.post("/admin/contenido/{m}/{l}/restaurar")
def admin_lesson_restore(request: Request, m: int, l: int):
    u = _lesson_admin_guard(request, m, l)
    with get_db() as c:
        c.execute("DELETE FROM lesson_overrides WHERE key=?", (f"{m}-{l}",))
    audit(u["email"], "restaurar_leccion", f"{m}-{l}")
    queued = _queue_lesson_audio(m, l)
    return RedirectResponse(f"/admin/contenido/{m}/{l}?audio={'encolado' if queued else 'pendiente'}", 303)


# ---------- CMS visual y roles ----------
def is_editor(u):
    if not u: return False
    if is_admin(u): return True
    try:
        with get_db() as c:
            return bool(c.execute("SELECT 1 FROM site_editors WHERE email=?", (u["email"],)).fetchone())
    except sqlite3.OperationalError:
        return False

def cms_csrf(request):
    token = request.session.get("cms_csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        request.session["cms_csrf"] = token
    return token

def check_cms_csrf(request, token):
    expected = request.session.get("cms_csrf", "")
    if not expected or not token or not hmac.compare_digest(expected, token):
        raise HTTPException(403, "Formulario vencido. Recarga la página e inténtalo de nuevo.")

@app.get("/admin/editor")
def cms_editor(request: Request):
    u = current_user(request)
    if not is_editor(u): return RedirectResponse("/login", 303)
    draft = site_content(False)
    with get_db() as c:
        editors = c.execute("SELECT email,created_at FROM site_editors ORDER BY email").fetchall() if is_admin(u) else []
        versions = c.execute("SELECT id,created_at,created_by FROM site_versions ORDER BY id DESC LIMIT 10").fetchall()
    return render(request, "admin_editor.html", draft=draft, csrf=cms_csrf(request), editors=editors,
                  can_manage_editors=is_admin(u), published=site_content(True), versions=versions)

@app.get("/admin/editor/vista-previa")
def cms_preview(request: Request):
    u = current_user(request)
    if not is_editor(u): return RedirectResponse("/login", 303)
    return render(request, "home.html", modules=CURSO, n=LESSONS_PER_MODULE, preview=True, site=site_content(False))

@app.post("/admin/editor/version/{vid}/restaurar")
def cms_restore_version(request: Request, vid: int, csrf: str = Form(...)):
    u = current_user(request)
    if not is_editor(u): raise HTTPException(403)
    check_cms_csrf(request, csrf)
    with get_db() as c:
        row = c.execute("SELECT json FROM site_versions WHERE id=?", (vid,)).fetchone()
        if not row: raise HTTPException(404)
        c.execute("UPDATE site_content SET draft_json=?, updated_at=? WHERE id=1", (row["json"], now()))
    audit(u["email"], "restaurar_version_cms", vid)
    return RedirectResponse("/admin/editor?guardado=1", 303)

def _parse_cms_list(raw, keys, max_items, max_len=500):
    if len(raw or "") > 30000: raise ValueError
    items = json.loads(raw or "[]")
    if not isinstance(items, list) or len(items) > max_items: raise ValueError
    out = []
    for it in items:
        if not isinstance(it, dict): raise ValueError
        out.append({k: str(it.get(k, "")).strip()[:max_len] for k in keys})
    return out

@app.post("/admin/editor/guardar")
def cms_save(request: Request, csrf: str = Form(...), hero_title: str = Form(...),
             hero_subtitle: str = Form(...), hero_cta: str = Form(...), announcement: str = Form(""),
             about_title: str = Form(...), about_text: str = Form(...), image_url: str = Form(""),
             theme_accent: str = Form("#c69b45"), sections_json: str = Form("[]"),
             testimonials_json: str = Form("[]"), faqs_json: str = Form("[]"),
             promo_text: str = Form(""), price_label: str = Form(""), alumni_price_label: str = Form(""),
             intent: str = Form("draft")):
    u = current_user(request)
    if not is_editor(u): raise HTTPException(403)
    check_cms_csrf(request, csrf)
    if intent not in {"draft", "publish"}: raise HTTPException(400, "Acción de guardado no válida.")
    image_url = image_url.strip()
    if image_url and not (image_url.startswith("https://") or image_url.startswith("/static/") or image_url.startswith("/media/")):
        raise HTTPException(400, "La imagen debe usar HTTPS o una ruta /static/ o /media/ local.")
    try:
        if len(sections_json) > 20000: raise ValueError
        raw_sections = json.loads(sections_json or "[]")
        if not isinstance(raw_sections, list) or len(raw_sections) > 8:
            raise ValueError
        custom_sections = []
        for sec in raw_sections:
            if not isinstance(sec, dict): raise ValueError
            sec_image = str(sec.get("image_url", "")).strip()
            sec_button_url = str(sec.get("button_url", "")).strip()
            if sec_image and not (sec_image.startswith("https://") or sec_image.startswith("/static/") or sec_image.startswith("/media/")): raise ValueError
            if sec_button_url and not (sec_button_url.startswith("https://") or (sec_button_url.startswith("/") and not sec_button_url.startswith("//") and "\\" not in sec_button_url)): raise ValueError
            custom_sections.append({
                "title": str(sec.get("title", "")).strip()[:120],
                "text": str(sec.get("text", "")).strip()[:1200],
                "image_url": sec_image[:500],
                "button_text": str(sec.get("button_text", "")).strip()[:60],
                "button_url": sec_button_url[:500]
            })
        if any(not x["title"] or not x["text"] for x in custom_sections): raise ValueError
        testimonials = _parse_cms_list(testimonials_json, ("name", "role", "text"), 6, 600)
        if any(not t["name"] or not t["text"] for t in testimonials): raise ValueError
        faqs = _parse_cms_list(faqs_json, ("q", "a"), 15, 600)
        if any(not f["q"] or not f["a"] for f in faqs): raise ValueError
    except (ValueError, TypeError, json.JSONDecodeError):
        raise HTTPException(400, "Las secciones nuevas no tienen un formato válido.")
    if not re.fullmatch(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?", theme_accent):
        theme_accent = "#c69b45"
    draft = {"hero_title": hero_title.strip()[:180], "hero_subtitle": hero_subtitle.strip()[:400],
             "hero_cta": hero_cta.strip()[:60], "announcement": announcement.strip()[:220],
             "about_title": about_title.strip()[:180], "about_text": about_text.strip()[:700],
             "image_url": image_url[:500], "theme_accent": theme_accent,
             "custom_sections": custom_sections, "testimonials": testimonials, "faqs": faqs,
             "promo_text": promo_text.strip()[:220], "price_label": price_label.strip()[:40],
             "alumni_price_label": alumni_price_label.strip()[:40]}
    if not draft["hero_title"] or not draft["about_title"]: raise HTTPException(400, "Completa los títulos obligatorios.")
    raw = json.dumps(draft, ensure_ascii=False)
    with get_db() as c:
        c.execute("INSERT INTO site_content(id,draft_json,published_json,updated_at) VALUES(1,?,?,?) "
                  "ON CONFLICT(id) DO UPDATE SET draft_json=excluded.draft_json,updated_at=excluded.updated_at",
                  (raw, json.dumps(DEFAULT_SITE_CONTENT, ensure_ascii=False), now()))
        if intent == "publish":
            c.execute("UPDATE site_content SET published_json=?,updated_at=? WHERE id=1", (raw, now()))
            c.execute("INSERT INTO site_versions(json,created_at,created_by) VALUES(?,?,?)", (raw, now(), u["email"]))
    if intent == "publish":
        audit(u["email"], "publicar_cms", 1)
        return RedirectResponse("/admin/editor?publicado=1", 303)
    return RedirectResponse("/admin/editor?guardado=1", 303)

@app.post("/admin/audio/{m}/{l}/{step}")
async def admin_upload_lesson_audio(
    request: Request, m: int, l: int, step: int,
    csrf: str = Form(...), audio: UploadFile = File(...),
):
    """Carga un MP3 al disco privado del curso; solo administrador."""
    u = current_user(request)
    if not is_admin(u): raise HTTPException(403)
    check_cms_csrf(request, csrf)
    data = lesson_data(m, l)
    if not data or not 1 <= step <= len(data.get("steps", [])):
        raise HTTPException(404, "Lección o paso no encontrado.")
    raw = await audio.read(LESSON_AUDIO_MAX_BYTES + 1)
    try:
        if len(raw) > LESSON_AUDIO_MAX_BYTES:
            raise HTTPException(413, "El MP3 supera el límite de 20 MB.")
        is_mp3 = raw.startswith(b"ID3") or (len(raw) >= 2 and raw[0] == 0xFF and (raw[1] & 0xE0) == 0xE0)
        if not is_mp3:
            raise HTTPException(400, "El archivo no parece ser un MP3 válido.")
        try:
            _save_lesson_audio(m, l, f"step{step:02d}.mp3", raw)
        except Exception as exc:
            audit("system", "audio_storage_failed", f"{m}-{l}-{step}", type(exc).__name__)
            raise HTTPException(503, "No se pudo guardar el audio en el almacenamiento configurado.")
    finally:
        await audio.close()
    audit(u["email"], "subir_audio_leccion", f"{m}-{l}-{step}", f"{len(raw)} bytes")
    return JSONResponse({"ok": True, "size_bytes": len(raw)}, headers={"Cache-Control": "no-store"})

@app.post("/admin/editor/subir-imagen")
async def cms_upload_image(request: Request, csrf: str = Form(...), image: UploadFile = File(...)):
    u = current_user(request)
    if not is_editor(u): raise HTTPException(403)
    check_cms_csrf(request, csrf)
    raw = await image.read(5 * 1024 * 1024 + 1)
    if len(raw) > 5 * 1024 * 1024:
        raise HTTPException(413, "La imagen supera el límite de 5 MB.")
    if Image is None: raise HTTPException(503, "El procesador de imágenes no está disponible.")
    try:
        source = Image.open(io.BytesIO(raw))
        if source.format not in {"JPEG", "PNG", "WEBP"} or source.width * source.height > 20_000_000:
            raise ValueError
        source.load()
        cleaned = source.convert("RGB")
        filename = secrets.token_hex(16) + ".webp"
        cleaned.save(MEDIA_DIR / filename, format="WEBP", quality=86, method=6)
    except Exception:
        raise HTTPException(400, "Archivo de imagen no válido. Usa JPG, PNG o WEBP.")
    draft = site_content(False)
    draft["image_url"] = f"/media/{filename}"
    raw_draft = json.dumps(draft, ensure_ascii=False)
    with get_db() as c:
        c.execute("INSERT INTO site_content(id,draft_json,published_json,updated_at) VALUES(1,?,?,?) "
                  "ON CONFLICT(id) DO UPDATE SET draft_json=excluded.draft_json,updated_at=excluded.updated_at",
                  (raw_draft, json.dumps(DEFAULT_SITE_CONTENT, ensure_ascii=False), now()))
    return RedirectResponse("/admin/editor?imagen=1", 303)


@app.post("/admin/editor/publicar")
def cms_publish(request: Request, csrf: str = Form(...)):
    u = current_user(request)
    if not is_editor(u): raise HTTPException(403)
    check_cms_csrf(request, csrf)
    with get_db() as c:
        row = c.execute("SELECT draft_json FROM site_content WHERE id=1").fetchone()
        if not row: return RedirectResponse("/admin/editor?error=borrador", 303)
        c.execute("UPDATE site_content SET published_json=?,updated_at=? WHERE id=1", (row["draft_json"], now()))
        c.execute("INSERT INTO site_versions(json,created_at,created_by) VALUES(?,?,?)", (row["draft_json"], now(), u["email"]))
    audit(u["email"], "publicar_cms", 1)
    return RedirectResponse("/admin/editor?publicado=1", 303)

@app.post("/admin/editores/agregar")
def cms_add_editor(request: Request, csrf: str = Form(...), email: str = Form(...)):
    u = current_user(request)
    if not is_admin(u): raise HTTPException(403)
    check_cms_csrf(request, csrf)
    email = email.strip().lower()
    if "@" not in email or len(email) > 254: raise HTTPException(400, "Correo no válido.")
    with get_db() as c:
        if not c.execute("SELECT 1 FROM users WHERE email=?", (email,)).fetchone():
            raise HTTPException(400, "La persona debe registrarse primero como usuario.")
        c.execute("INSERT OR IGNORE INTO site_editors(email,created_at,created_by) VALUES(?,?,?)",
                  (email, now(), u["email"]))
    audit(u["email"], "agregar_editor", email)
    return RedirectResponse("/admin/editor#editores", 303)

@app.post("/admin/editores/quitar")
def cms_remove_editor(request: Request, csrf: str = Form(...), email: str = Form(...)):
    u = current_user(request)
    if not is_admin(u): raise HTTPException(403)
    check_cms_csrf(request, csrf)
    email = email.strip().lower()
    if email not in ADMINS:
        with get_db() as c: c.execute("DELETE FROM site_editors WHERE email=?", (email,))
    audit(u["email"], "quitar_editor", email)
    return RedirectResponse("/admin/editor#editores", 303)

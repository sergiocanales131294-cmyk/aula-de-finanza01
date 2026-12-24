-- Schema de la base de datos SQLite para Aula de Finanzas.
-- Idempotente: usa CREATE TABLE IF NOT EXISTS y ALTER TABLE ADD COLUMN protegido.
-- Ejecutado automáticamente al arrancar la app (ver app/main.py lifespan).

-- Usuarios
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    pw TEXT NOT NULL,
    name TEXT NOT NULL,
    country TEXT,
    accepted_terms_at TEXT,
    created TEXT,
    sub_status TEXT DEFAULT 'none',
    ends_at TEXT,
    sub_id TEXT,
    alumni_sub_id TEXT,
    -- Columnas del programa de referidos (agregadas en v9)
    ref_code TEXT,
    referred_by TEXT,
    course_completed_at TEXT,
    alumni_until TEXT,
    ref_window_until TEXT,
    admin_suspended INTEGER NOT NULL DEFAULT 0,
    test_access INTEGER NOT NULL DEFAULT 0,
    -- Segundo factor (TOTP) y epoch de sesión para invalidar cookies al
    -- cambiar la contraseña (agregados en v10)
    totp_secret TEXT,
    totp_enabled INTEGER NOT NULL DEFAULT 0,
    session_epoch INTEGER NOT NULL DEFAULT 0
);

-- Progreso de exámenes
CREATE TABLE IF NOT EXISTS progress (
    user_id INTEGER,
    key TEXT,
    score INTEGER,
    at TEXT,
    PRIMARY KEY(user_id, key)
);

-- Posición dentro de cada lección (avatar, paso actual, etc.)
CREATE TABLE IF NOT EXISTS lesson_pos (
    user_id INTEGER,
    key TEXT,
    step INTEGER,
    sent INTEGER,
    reach INTEGER,
    done INTEGER,
    at TEXT,
    PRIMARY KEY(user_id, key)
);

-- Certificados verificables
CREATE TABLE IF NOT EXISTS certs (
    code TEXT PRIMARY KEY,
    user_id INTEGER,
    scope TEXT,
    name TEXT,
    issued TEXT,
    UNIQUE(user_id, scope)
);

-- Comisiones del programa de referidos
CREATE TABLE IF NOT EXISTS commissions (
    id INTEGER PRIMARY KEY,
    referrer_id INTEGER,
    referred_id INTEGER,
    invoice_id TEXT UNIQUE,
    amount INTEGER,
    currency TEXT,
    status TEXT DEFAULT 'pendiente',
    created TEXT
);

-- Indices útiles
CREATE UNIQUE INDEX IF NOT EXISTS ux_ref ON users(ref_code);
CREATE INDEX IF NOT EXISTS idx_users_referred_by ON users(referred_by);
CREATE INDEX IF NOT EXISTS idx_progress_user ON progress(user_id);
CREATE INDEX IF NOT EXISTS idx_lesson_pos_user ON lesson_pos(user_id);
CREATE INDEX IF NOT EXISTS idx_certs_user ON certs(user_id);
CREATE INDEX IF NOT EXISTS idx_comms_referrer ON commissions(referrer_id);
CREATE INDEX IF NOT EXISTS idx_comms_referred ON commissions(referred_id);
CREATE INDEX IF NOT EXISTS idx_comms_status ON commissions(status);

-- CMS visual: borradores y versión publicada de la landing
CREATE TABLE IF NOT EXISTS site_content (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  draft_json TEXT NOT NULL,
  published_json TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS site_editors (
  id INTEGER PRIMARY KEY,
  email TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL,
  created_by TEXT
);

-- Control de intentos de autenticación (ventana móvil por IP hasheada).
CREATE TABLE IF NOT EXISTS auth_attempts (
    id INTEGER PRIMARY KEY,
    ip_hash TEXT NOT NULL,
    attempted_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_auth_attempts_ip_time ON auth_attempts(ip_hash, attempted_at);

-- Idempotencia para pagos/refunds recibidos por webhook.
CREATE TABLE IF NOT EXISTS processed_events (
    event_key TEXT PRIMARY KEY,
    processed_at TEXT NOT NULL
);

-- Pagos reales confirmados por webhook (una fila por invoice de Stripe).
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    invoice_id TEXT UNIQUE NOT NULL,
    subscription_id TEXT,
    variant_id TEXT,
    kind TEXT DEFAULT 'principal',
    amount INTEGER DEFAULT 0,
    currency TEXT DEFAULT 'USD',
    status TEXT DEFAULT 'pagado',
    created TEXT,
    updated_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_payments_user ON payments(user_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);

-- Intentos de examen (aprobados y reprobados) para historial real del estudiante.
CREATE TABLE IF NOT EXISTS exam_attempts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    key TEXT NOT NULL,
    score INTEGER NOT NULL,
    passed INTEGER NOT NULL DEFAULT 0,
    at TEXT
);
CREATE INDEX IF NOT EXISTS idx_attempts_user ON exam_attempts(user_id);

-- Clics en enlaces de referido (seguimiento de visitas y campañas utm_campaign).
CREATE TABLE IF NOT EXISTS ref_clicks (
    id INTEGER PRIMARY KEY,
    referrer_id INTEGER,
    ref_code TEXT,
    campaign TEXT,
    at TEXT
);
CREATE INDEX IF NOT EXISTS idx_ref_clicks_referrer ON ref_clicks(referrer_id);

-- Solicitudes de retiro de comisiones (flujo: pendiente -> pagada/rechazada).
CREATE TABLE IF NOT EXISTS payout_requests (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    amount INTEGER NOT NULL,
    currency TEXT DEFAULT 'USD',
    status TEXT DEFAULT 'pendiente',
    method TEXT,
    account TEXT,
    network TEXT,
    note TEXT,
    created TEXT,
    processed_at TEXT,
    processed_by TEXT
);
CREATE INDEX IF NOT EXISTS idx_payouts_user ON payout_requests(user_id);
CREATE INDEX IF NOT EXISTS idx_payouts_status ON payout_requests(status);

-- Bandeja de soporte: hilos independientes por asunto, con mensajes bidireccionales.
CREATE TABLE IF NOT EXISTS support_threads (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'abierto',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS support_messages (
    id INTEGER PRIMARY KEY,
    thread_id INTEGER NOT NULL,
    sender_id INTEGER NOT NULL,
    sender_role TEXT NOT NULL CHECK(sender_role IN ('student','admin')),
    body TEXT NOT NULL,
    created_at TEXT NOT NULL,
    read_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_support_threads_updated ON support_threads(updated_at);
CREATE INDEX IF NOT EXISTS idx_support_messages_thread ON support_messages(thread_id,id);
CREATE INDEX IF NOT EXISTS idx_support_messages_unread ON support_messages(sender_role,read_at);
CREATE TABLE IF NOT EXISTS support_attachments (
    id INTEGER PRIMARY KEY,
    message_id INTEGER NOT NULL,
    storage_key TEXT NOT NULL UNIQUE,
    original_name TEXT NOT NULL,
    size_bytes INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_support_attachments_message ON support_attachments(message_id);

-- Registro de auditoría de acciones administrativas.
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY,
    admin_email TEXT,
    action TEXT NOT NULL,
    target TEXT,
    detail TEXT,
    at TEXT
);

-- Versiones publicadas del CMS (para restaurar una versión anterior).
CREATE TABLE IF NOT EXISTS site_versions (
    id INTEGER PRIMARY KEY,
    json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    created_by TEXT
);

-- Contenido editable de lecciones desde administración (sobrescribe el JSON
-- del archivo cuando existe data_json; published=0 oculta la lección).
CREATE TABLE IF NOT EXISTS lesson_overrides (
    key TEXT PRIMARY KEY,
    data_json TEXT,
    published INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT,
    updated_by TEXT
);

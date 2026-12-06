"""Verificación de los flujos mejorados: checkout tras registro, menú de
estudiante solo con pago, enlace de referido en el panel, retiro con datos
de pago y aviso por correo al responsable.

Ejecutar: python tests/verify_flujos.py
"""
import os, sys, tempfile, json, hmac, hashlib, sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
with tempfile.TemporaryDirectory() as td:
    os.environ["DB_PATH"] = str(Path(td) / "verify.db")
    os.environ["SECRET_KEY"] = "verify-secret-key-which-is-long-enough-123456789"
    os.environ["ADMIN_EMAILS"] = "admin@example.com"
    os.environ["APP_URL"] = "http://testserver"
    os.environ["HTTPS_ONLY"] = "0"
    os.environ["ENVIRONMENT"] = "development"
    os.environ["STRIPE_SECRET_KEY"] = "sk_test_fake"
    os.environ["STRIPE_PRICE_ID"] = "price_29"
    os.environ["STRIPE_WEBHOOK_SECRET"] = "whsec_fake"
    from app.db import init_db, get_db
    init_db(str(ROOT / "app" / "schema.sql"))
    from fastapi.testclient import TestClient
    from app.main import app
    ORIGIN = {"Origin": "http://testserver"}

    with TestClient(app) as client:
        # --- 1. Registro -> directo a la página de compra (checkout) ---
        reg = client.post("/registro", headers=ORIGIN, data={
            "name": "Alumno Prueba", "email": "alumno@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"
        }, follow_redirects=False)
        assert reg.status_code == 303 and reg.headers["location"] == "/suscribirse", reg.headers

        page = client.get("/suscribirse")
        assert page.status_code == 200
        assert "Completa tu compra" in page.text and "Tu pedido" in page.text
        assert "Registro" in page.text and "Pago" in page.text  # pasos
        # Sin pago: el menú de estudiante NO aparece; solo "Completar mi compra"
        assert "Completar mi compra" in page.text and 'href="/soporte"' in page.text
        assert client.get("/soporte").status_code == 200  # soporte disponible también para consultas de acceso/facturación
        assert "Mi curso" not in page.text and "Mi panel" not in page.text

        # --- 2. Sin pago no se entra al aula ni al panel ---
        assert client.get("/curso", follow_redirects=False).status_code == 303
        assert client.get("/panel", follow_redirects=False).headers["location"] == "/suscribirse"
        assert client.get("/leccion/1/1", follow_redirects=False).status_code == 303

        # --- 3. Login sin pago -> directo a completar la compra ---
        client.post("/salir", headers=ORIGIN)
        login = client.post("/login", headers=ORIGIN, data={
            "email": "alumno@example.com", "password": "ClaveSegura123"}, follow_redirects=False)
        assert login.status_code == 303 and login.headers["location"] == "/suscribirse"

        # --- 4. Pago confirmado por webhook -> acceso al aula ---
        import time
        payload = {"id": "evt_1", "type": "checkout.session.completed",
                   "data": {"object": {"id": "cs_1", "payment_status": "paid",
                                       "client_reference_id": "1", "subscription": "sub-1",
                                       "payment_intent": "pi_1", "amount_total": 2900,
                                       "currency": "usd", "metadata": {"kind": "principal"}}}}
        raw = json.dumps(payload).encode()
        ts = str(int(time.time()))
        sig = hmac.new(b"whsec_fake", f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()
        assert client.post("/webhooks/stripe", content=raw,
                           headers={"Stripe-Signature": f"t={ts},v1={sig}"}).status_code == 200

        home = client.get("/")
        assert "Mi curso" in home.text and "Mi progreso" in home.text  # menú propio del estudiante con pago activo
        assert "¡Qué bueno verte de nuevo!" in home.text and "Ir a mi curso" in home.text
        nav = home.text.split("<nav class=\"top\">", 1)[1].split("</nav>", 1)[0]
        assert 'href="/muestra"' not in nav and 'href="/#temario"' not in nav
        assert 'href="/panel"' in nav and 'href="/curso"' in nav and 'href="/soporte"' in nav
        assert "29 USD" not in home.text and "Comprar el curso" not in home.text
        assert "Crear cuenta" not in home.text and "Iniciar sesión" not in home.text
        assert "Correo de soporte" not in home.text
        assert 'href="/curso">Ir a mi curso' in home.text and 'href="/panel">Ver mi progreso' in home.text
        assert "de 100 clases completadas" in home.text and "Tu progreso se guarda automáticamente" in home.text
        assert client.get("/curso").status_code == 200
        panel = client.get("/panel")
        assert panel.status_code == 200 and "Tu progreso" in panel.text
        assert "Programa de referidos" in panel.text  # aún sin completar: progreso hacia el desbloqueo
        assert client.get("/perfil").status_code == 200
        support_inbox = client.get("/soporte")
        assert support_inbox.status_code == 200 and "Aún no tienes conversaciones" in support_inbox.text
        assert "Nueva conversación" in support_inbox.text
        assert "support-messages" not in support_inbox.text  # la bandeja no muestra el chat expandido
        support_page = client.get("/soporte/nuevo")
        assert support_page.status_code == 200 and "Nueva conversación" in support_page.text
        support_token = support_page.text.split('name="csrf" value="', 1)[1].split('"', 1)[0]
        from io import BytesIO
        from PIL import Image
        capture = BytesIO(); Image.new("RGB", (24, 18), (30, 80, 150)).save(capture, format="PNG")
        support_send = client.post("/soporte", headers=ORIGIN, data={
            "csrf": support_token, "subject": "No puedo abrir una lección", "body": "La clase se queda cargando."
        }, files={"images": ("pantalla.png", capture.getvalue(), "image/png")}, follow_redirects=False)
        assert support_send.status_code == 303
        with get_db() as c:
            support_thread = c.execute("SELECT * FROM support_threads WHERE user_id=1 ORDER BY id DESC LIMIT 1").fetchone()
            attachment = c.execute("SELECT * FROM support_attachments ORDER BY id DESC LIMIT 1").fetchone()
        assert support_send.headers["location"] == f"/soporte/{support_thread['id']}?enviado=1"
        inbox_after_send = client.get("/soporte")
        assert "No puedo abrir una lección" in inbox_after_send.text and "La clase se queda cargando." in inbox_after_send.text
        assert "support-messages" not in inbox_after_send.text
        private_image = client.get(f"/soporte/adjunto/{attachment['id']}")
        assert private_image.status_code == 200 and private_image.headers["content-type"] == "image/webp"
        assert client.get(f"/media/{attachment['storage_key']}").status_code == 404

        # --- 5. Completar el curso -> enlace de referido en el panel ---
        with get_db() as c:
            from app.main import CURSO, LESSONS_PER_MODULE, now
            for m in CURSO:
                for i in range(1, LESSONS_PER_MODULE + 1):
                    c.execute("INSERT OR REPLACE INTO progress(user_id,key,score,at) VALUES(1,?,?,?)",
                              (f"{m['n']}-{i}", 90, now()))
            c.execute("INSERT OR REPLACE INTO certs VALUES('ABC123FINAL',1,'final','Alumno Prueba',?)", (now(),))
            c.execute("UPDATE users SET course_completed_at=?, ref_window_until=?, ref_code='AUFN_00001' WHERE id=1",
                      (now(), "2030-01-01T00:00:00"))
        home = client.get("/")
        assert "100%" in home.text and "Comparte el curso" in home.text
        assert "29 USD" not in home.text
        panel = client.get("/panel")
        assert "Tu enlace de referido" in panel.text and "AUFN_00001" in panel.text
        assert "http://testserver/?ref=AUFN_00001" in panel.text
        ref = client.get("/referidos")
        assert ref.status_code == 200 and "Tu enlace de referido" in ref.text

        # --- 6. Saldo >= 60 USD -> formulario de retiro con datos de pago ---
        with get_db() as c:
            for i in range(4):  # 4 x 20 USD = 80 USD pendientes
                c.execute("INSERT INTO commissions(referrer_id,referred_id,invoice_id,amount,currency,created) VALUES(1,99,?,2000,'USD',?)",
                          (f"inv-{i}", now()))
        panel = client.get("/panel")
        assert "Solicitar retiro" in panel.text and 'name="account"' in panel.text
        assert 'name="method"' in panel.text and 'name="network"' in panel.text

        # --- 7. Solicitar retiro -> crea la solicitud y avisa al responsable ---
        out = client.post("/referidos/retiro", headers=ORIGIN, data={
            "amount": "80", "method": "paypal", "account": "alumno@ejemplo.com", "network": ""
        }, follow_redirects=False)
        assert out.status_code == 303, out.status_code
        with get_db() as c:
            p = c.execute("SELECT * FROM payout_requests WHERE user_id=1").fetchone()
            assert p and p["amount"] == 8000 and p["method"] == "paypal" and p["account"] == "alumno@ejemplo.com"
            # Sin SMTP configurado el aviso queda en auditoría (nunca bloquea el retiro)
            av = c.execute("SELECT action FROM audit_log WHERE action='aviso_sin_smtp'").fetchone()
            assert av, "debe quedar constancia del aviso al responsable"
            solic = c.execute("SELECT COUNT(*) FROM commissions WHERE referrer_id=1 AND status='solicitada'").fetchone()[0]
            assert solic == 4

        # --- 8. Panel admin y páginas nuevas renderizan (como administrador) ---
        client.post("/salir", headers=ORIGIN)
        client.post("/registro", headers=ORIGIN, data={
            "name": "Admin Prueba", "email": "admin@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"})
        assert client.get("/admin/panel", follow_redirects=False).status_code == 200
        assert client.get("/admin/usuario/1", follow_redirects=False).status_code == 200
        assert client.get("/admin/contenido", follow_redirects=False).status_code == 200
        assert client.get("/admin/contenido/1/1", follow_redirects=False).status_code == 200
        adm = client.get("/admin/panel").text
        assert "Avisos por correo de retiros (SMTP)" in adm
        assert "Bandeja de soporte" in adm and "No puedo abrir una lección" in adm and "1 sin leer" in adm
        with get_db() as c:
            support_thread = c.execute("SELECT id FROM support_threads WHERE user_id=1").fetchone()
        thread_page = client.get(f"/admin/soporte/{support_thread['id']}")
        assert thread_page.status_code == 200 and "La clase se queda cargando." in thread_page.text and "pantalla.png" in thread_page.text
        admin_support_token = thread_page.text.split('name="csrf" value="', 1)[1].split('"', 1)[0]
        reply = client.post(f"/admin/soporte/{support_thread['id']}", headers=ORIGIN, data={
            "csrf": admin_support_token, "action": "reply", "body": "Prueba con otra ventana del navegador."
        }, follow_redirects=False)
        assert reply.status_code == 303
        # El admin procesa el retiro
        pay = client.post(f"/admin/retiro/{p['id']}/pagar", headers=ORIGIN, data={"note": "tx-123"}, follow_redirects=False)
        assert pay.status_code == 303
        with get_db() as c:
            assert c.execute("SELECT status FROM payout_requests WHERE id=?", (p["id"],)).fetchone()[0] == "pagada"
        # Volver como estudiante para el resto de la prueba
        client.post("/salir", headers=ORIGIN)
        client.post("/login", headers=ORIGIN, data={
            "email": "alumno@example.com", "password": "ClaveSegura123"})
        unread_course = client.get("/curso")
        unread_nav = unread_course.text.split("<nav class=\"top\">", 1)[1].split("</nav>", 1)[0]
        assert 'class="unread-pill">1</b>' in unread_nav
        assert client.get("/soporte/no-leidos").json()["count"] == 1
        student_support = client.get(f"/soporte/{support_thread['id']}")
        assert "Prueba con otra ventana del navegador." in student_support.text
        assert "La clase se queda cargando." in student_support.text and "pantalla.png" in student_support.text
        assert "Soporte técnico de Aula de Finanzas" in student_support.text
        assert 'href="/soporte/nuevo"' not in student_support.text
        read_nav = student_support.text.split("<nav class=\"top\">", 1)[1].split("</nav>", 1)[0]
        assert 'class="unread-pill"' not in read_nav
        assert client.get("/soporte/no-leidos").json()["count"] == 0
        other_subject_page = client.get("/soporte/nuevo")
        other_token = other_subject_page.text.split('name="csrf" value="', 1)[1].split('"', 1)[0]
        other_send = client.post("/soporte", headers=ORIGIN, data={
            "csrf": other_token, "subject": "Consulta sobre otro tema", "body": "Tengo otra pregunta distinta."
        }, follow_redirects=False)
        assert other_send.status_code == 303
        inbox_two_threads = client.get("/soporte")
        assert "No puedo abrir una lección" in inbox_two_threads.text
        assert "Consulta sobre otro tema" in inbox_two_threads.text
        with get_db() as c:
            assert c.execute("SELECT COUNT(*) FROM support_threads WHERE user_id=1").fetchone()[0] == 2

        # --- 9. Perfil editable ---
        upd = client.post("/perfil", headers=ORIGIN, data={"name": "Alumno Nuevo Nombre", "country": "Costa Rica"}, follow_redirects=False)
        assert upd.status_code == 303
        assert "Alumno Nuevo Nombre" in client.get("/perfil").text

# Migración de la primera versión (un hilo único por usuario) conserva los hilos
# existentes y elimina el UNIQUE para permitir asuntos separados.
from app import db as db_module
legacy_dir = tempfile.TemporaryDirectory()
legacy_path = str(Path(legacy_dir.name) / "legacy.db")
legacy_conn = sqlite3.connect(legacy_path)
legacy_conn.execute("CREATE TABLE support_threads(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL UNIQUE,subject TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'abierto',created_at TEXT NOT NULL,updated_at TEXT NOT NULL)")
legacy_conn.execute("CREATE INDEX idx_support_threads_updated ON support_threads(updated_at)")
legacy_conn.execute("INSERT INTO support_threads VALUES(1,7,'Tema anterior','respondido','hoy','hoy')")
legacy_conn.commit(); legacy_conn.close()
old_db_path = db_module.DB_PATH
db_module.DB_PATH = legacy_path
try:
    from app.main import _migrate_support_threads
    _migrate_support_threads()
    with db_module.get_db() as c:
        assert c.execute("SELECT subject FROM support_threads WHERE id=1").fetchone()[0] == "Tema anterior"
        c.execute("INSERT INTO support_threads(user_id,subject,created_at,updated_at) VALUES(7,'Otro asunto','ahora','ahora')")
        assert c.execute("SELECT COUNT(*) FROM support_threads WHERE user_id=7").fetchone()[0] == 2
finally:
    db_module.DB_PATH = old_db_path
    legacy_dir.cleanup()

print("OK: checkout tras registro, acceso al curso, bandeja y múltiples conversaciones de soporte por usuario, capturas privadas, respuestas admin y migración de hilos antiguos")

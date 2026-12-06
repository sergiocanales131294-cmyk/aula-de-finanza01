"""Pruebas locales de humo. Ejecutar: python tests/smoke_check.py"""
import os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
with tempfile.TemporaryDirectory() as td:
    os.environ["DB_PATH"] = str(Path(td) / "smoke.db")
    os.environ["SECRET_KEY"] = "smoke-test-secret-key-which-is-long-enough-123456"
    os.environ["ADMIN_EMAILS"] = "admin@example.com"
    os.environ["APP_URL"] = "http://testserver"
    os.environ["HTTPS_ONLY"] = "0"
    os.environ["ENVIRONMENT"] = "development"
    os.environ["LEMONSQUEEZY_WEBHOOK_SECRET"] = "webhook-test-secret"
    from app.db import init_db, get_db
    init_db(str(ROOT / "app" / "schema.sql"))
    with get_db() as conn:
        tables = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    required = {"users", "progress", "certs", "commissions", "site_content", "site_editors", "auth_attempts", "processed_events"}
    assert required <= tables, required - tables

    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as client:
        assert client.get("/healthz").status_code == 200
        assert client.get("/terminos").status_code == 200
        assert client.get("/privacidad").status_code == 200
        home = client.get("/")
        assert home.status_code == 200 and "Ver clase de muestra gratis" in home.text
        sample = client.get("/muestra")
        assert sample.status_code == 200 and "Clase de muestra gratuita" in sample.text
        assert "Bienvenida y objetivos" in sample.text and "Gastos fijos, variables y discrecionales" not in sample.text
        assert client.get("/leccion/1/1", follow_redirects=False).status_code == 303
        # El navegador debe enviar Origin/Referer en peticiones mutables.
        assert client.post("/salir", follow_redirects=False).status_code == 403
        assert client.post("/salir", headers={"Origin": "http://testserver"}, follow_redirects=False).status_code == 303
        reg = client.post("/registro", headers={"Origin": "http://testserver"}, data={
            "name": "Administrador de Prueba", "email": "admin@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"
        }, follow_redirects=False)
        assert reg.status_code == 303
        assert client.get("/admin/panel").status_code == 200
        editor_page = client.get("/admin/editor")
        assert editor_page.status_code == 200 and "sectionsBuilder" in editor_page.text
        import re, json, hmac, hashlib
        csrf = re.search(r'name="csrf" value="([^"]+)"', editor_page.text).group(1)
        save = client.post("/admin/editor/guardar", headers={"Origin": "http://testserver"}, data={
            "csrf": csrf, "hero_title": "Landing de prueba", "hero_subtitle": "Descripción de prueba",
            "hero_cta": "Entrar", "announcement": "Aviso", "about_title": "Presentación",
            "about_text": "Texto de presentación", "image_url": "", "theme_accent": "#c69b45",
            "sections_json": json.dumps([{"title":"Sección de prueba","text":"Texto de prueba","image_url":"","button_text":"","button_url":""}])
        }, follow_redirects=False)
        assert save.status_code == 303
        pub = client.post("/admin/editor/publicar", headers={"Origin": "http://testserver"}, data={"csrf": csrf}, follow_redirects=False)
        assert pub.status_code == 303 and "Sección de prueba" in client.get("/").text
        from PIL import Image
        from io import BytesIO
        img_buf = BytesIO(); Image.new("RGB", (12, 12), (200, 150, 80)).save(img_buf, format="PNG")
        uploaded = client.post("/admin/editor/subir-imagen", headers={"Origin": "http://testserver"},
                               data={"csrf": csrf}, files={"image": ("cover.png", img_buf.getvalue(), "image/png")},
                               follow_redirects=False)
        assert uploaded.status_code == 303
        with get_db() as conn:
            draft_img = json.loads(conn.execute("SELECT draft_json FROM site_content WHERE id=1").fetchone()[0])["image_url"]
        assert draft_img.startswith("/media/") and client.get(draft_img).status_code == 200
        payload = {"meta":{"event_name":"subscription_created","custom_data":{"user_id":"1"}},
                   "data":{"id":"sub-test-1","attributes":{"status":"active","ends_at":"2030-01-01T00:00:00Z","variant_id":123}}}
        raw = json.dumps(payload).encode()
        sig = hmac.new(b"webhook-test-secret", raw, hashlib.sha256).hexdigest()
        wh = client.post("/webhooks/lemonsqueezy", content=raw, headers={"X-Signature":sig})
        assert wh.status_code == 200
        payment_payload = {"meta":{"event_name":"subscription_payment_success","custom_data":{"user_id":"1"}},
                           "data":{"id":"invoice-test-1","attributes":{"status":"paid","subtotal":2900,"currency":"USD","variant_id":123}}}
        payment_raw = json.dumps(payment_payload).encode()
        payment_sig = hmac.new(b"webhook-test-secret", payment_raw, hashlib.sha256).hexdigest()
        payment = client.post("/webhooks/lemonsqueezy", content=payment_raw, headers={"X-Signature":payment_sig})
        duplicate = client.post("/webhooks/lemonsqueezy", content=payment_raw, headers={"X-Signature":payment_sig})
        assert payment.status_code == 200 and duplicate.json().get("duplicate") is True
        with get_db() as conn:
            u = conn.execute("SELECT sub_status,sub_id FROM users WHERE email='admin@example.com'").fetchone()
        assert u["sub_status"] == "active" and u["sub_id"] == "sub-test-1"
        assert client.get("/curso", follow_redirects=False).status_code == 200
        with TestClient(app) as student:
            student_reg = student.post("/registro", headers={"Origin": "http://testserver"}, data={
                "name":"Alumno de Prueba", "email":"alumno@example.com", "country":"Nicaragua",
                "password":"ClaveSegura123", "password2":"ClaveSegura123", "terms":"on"
            }, follow_redirects=False)
            assert student_reg.status_code == 303
            subscribe_page = student.get("/suscribirse")
            assert subscribe_page.status_code == 200 and "Los pagos se están habilitando" in subscribe_page.text
            assert "Completar mi compra" in subscribe_page.text and "Mi curso" not in subscribe_page.text
            assert 'action="/pagar"' not in subscribe_page.text
            assert student.post("/pagar", headers={"Origin":"http://testserver"}, follow_redirects=False).status_code == 503
print("OK: esquema, health check, landing, muestra pública limitada, aula privada, CSRF de origen, registro, CMS, subida de imagen, pagos bloqueados sin datos/configuración legal, webhook HMAC e idempotencia")

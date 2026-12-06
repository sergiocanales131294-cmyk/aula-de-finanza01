"""Verifica la rama alumni del checkout y la ventana de referidos vencida."""
import os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
with tempfile.TemporaryDirectory() as td:
    os.environ["DB_PATH"] = str(Path(td) / "alumni.db")
    os.environ["SECRET_KEY"] = "alumni-secret-key-which-is-long-enough-1234567890"
    os.environ["ADMIN_EMAILS"] = "admin@example.com"
    os.environ["APP_URL"] = "http://testserver"
    os.environ["HTTPS_ONLY"] = "0"
    os.environ["ENVIRONMENT"] = "development"
    from app.db import init_db, get_db
    init_db(str(ROOT / "app" / "schema.sql"))
    from fastapi.testclient import TestClient
    from app.main import app
    ORIGIN = {"Origin": "http://testserver"}

    with TestClient(app) as client:
        client.post("/registro", headers=ORIGIN, data={
            "name": "Graduado Prueba", "email": "grad@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"})
        with get_db() as c:
            from app.main import CURSO, LESSONS_PER_MODULE, now
            for m in CURSO:
                for i in range(1, LESSONS_PER_MODULE + 1):
                    c.execute("INSERT OR REPLACE INTO progress(user_id,key,score,at) VALUES(1,?,?,?)",
                              (f"{m['n']}-{i}", 90, now()))
            # Curso completado, ventana vencida, sin suscripción activa
            c.execute("UPDATE users SET course_completed_at=?, ref_window_until=?, ref_code='AUFN_00001', sub_status='expired' WHERE id=1",
                      (now(), "2020-01-01T00:00:00"))
        # Checkout muestra la renovación alumni (no la suscripción completa como principal)
        page = client.get("/suscribirse")
        assert page.status_code == 200
        assert "Renovación alumni" in page.text and "Tu pedido" in page.text
        # Sin acceso activo: el menú de estudiante sigue oculto
        assert "Completar mi compra" in page.text and "Mi curso" not in page.text
        # Referidos: sin acceso activo redirige al checkout (donde está la renovación alumni)
        ref = client.get("/referidos", follow_redirects=False)
        assert ref.status_code == 303 and ref.headers["location"] == "/suscribirse"
        # Panel: sin acceso activo redirige al checkout
        assert client.get("/panel", follow_redirects=False).headers["location"] == "/suscribirse"

print("OK: rama alumni del checkout, ventana vencida y bloqueo sin acceso")

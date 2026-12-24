"""Verifica el diagnóstico de configuración de pagos y public_base.

Simula la configuración rota típica: STRIPE_PRICE_ID="29" (monto en vez de
ID), sin datos legales y APP_URL con otro dominio. La app debe decir
exactamente qué está mal en el panel admin y nunca construir enlaces con
un Host de petición que no coincida con APP_URL.

Ejecutar: python tests/verify_diagnostico.py
"""
import os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
with tempfile.TemporaryDirectory() as td:
    os.environ["DB_PATH"] = str(Path(td) / "diag.db")
    os.environ["SECRET_KEY"] = "diag-secret-key-which-is-long-enough-1234567890"
    os.environ["ADMIN_EMAILS"] = "admin@example.com"
    os.environ["APP_URL"] = "https://otro-dominio-equivocado.example.com"
    os.environ["HTTPS_ONLY"] = "0"
    os.environ["ENVIRONMENT"] = "development"
    os.environ["STRIPE_SECRET_KEY"] = "sk_test_fake"
    os.environ["STRIPE_PRICE_ID"] = "29"          # mal: es el monto, no el ID
    os.environ["STRIPE_ALUMNI_PRICE_ID"] = "10"   # mal: es el monto, no el ID
    os.environ["STRIPE_WEBHOOK_SECRET"] = "whsec_fake"
    # Sin datos legales (CONTACT_EMAIL, BUSINESS_*, etc.)
    from app.db import init_db, get_db
    init_db(str(ROOT / "app" / "schema.sql"))
    from fastapi.testclient import TestClient
    import app.main as M
    from app.main import app, config_diagnostics, public_base
    ORIGIN = {"Origin": "http://testserver"}

    # 1. El diagnóstico detecta cada problema
    class FakeURL:
        scheme = "http"
    class FakeReq:
        headers = {"host": "testserver"}
        url = FakeURL()
    diag = config_diagnostics(FakeReq())
    texts = " | ".join(t for _, t in diag)
    assert "CONTACT_EMAIL" in texts and "BUSINESS_NAME" in texts, texts
    assert "STRIPE_PRICE_ID no parece un ID de precio válido" in texts, texts
    assert "STRIPE_ALUMNI_PRICE_ID no parece un ID de precio válido" in texts, texts
    assert "APP_URL" in texts and "no coincide con el dominio actual" in texts, texts
    bad = [t for ok, t in diag if not ok]
    assert len(bad) >= 4, bad

    # 2. public_base NO construye enlaces con un Host ajeno (anti host-header
    #    poisoning): respeta APP_URL salvo que el Host coincida con ella.
    assert public_base(FakeReq()) == "https://otro-dominio-equivocado.example.com", public_base(FakeReq())
    class FakeReqOk:
        headers = {"host": "otro-dominio-equivocado.example.com", "x-forwarded-proto": "https"}
        url = FakeURL()
    assert public_base(FakeReqOk()) == "https://otro-dominio-equivocado.example.com", public_base(FakeReqOk())
    assert public_base(None) == "https://otro-dominio-equivocado.example.com"

    with TestClient(app) as client:
        client.post("/registro", headers=ORIGIN, data={
            "name": "Admin Diag", "email": "admin@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"})
        # 3. El panel admin muestra el diagnóstico
        adm = client.get("/admin/panel")
        assert adm.status_code == 200
        assert "STRIPE_PRICE_ID no parece un ID de precio válido" in adm.text
        assert "CONTACT_EMAIL" in adm.text
        # 4. La página de compra (vista admin) también lo muestra
        sub = client.get("/suscribirse")
        assert sub.status_code == 200 and "no parece un ID de precio válido" in sub.text
        # 5. Un estudiante normal NO ve el diagnóstico
        client.post("/salir", headers=ORIGIN)
        client.post("/registro", headers=ORIGIN, data={
            "name": "Alumno Diag", "email": "alumno@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"})
        sub2 = client.get("/suscribirse")
        assert sub2.status_code == 200 and "no parece un ID de precio válido" not in sub2.text

print("OK: diagnóstico detecta precios inválidos, datos legales faltantes y APP_URL incorrecta; public_base ignora Host ajeno y usa APP_URL; el diagnóstico solo lo ve el admin")

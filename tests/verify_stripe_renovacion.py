"""Verifica la renovación automática 29 -> 10 USD con Stripe (schedule).

Simula la API de Stripe (GET suscripción / POST schedule) y comprueba:
- Al confirmarse el checkout principal se crea el schedule 29 -> 10.
- Es idempotente: si la suscripción ya tiene schedule, no se crea otro.
- Una factura de renovación a 10 USD de la suscripción principal se registra
  como 'principal' (no como 'alumni').

Ejecutar: python tests/verify_stripe_renovacion.py
"""
import os, sys, tempfile, json, hmac, hashlib, time
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
with tempfile.TemporaryDirectory() as td:
    os.environ["DB_PATH"] = str(Path(td) / "stripe.db")
    os.environ["SECRET_KEY"] = "stripe-secret-key-which-is-long-enough-1234567890"
    os.environ["ADMIN_EMAILS"] = "admin@example.com"
    os.environ["APP_URL"] = "http://testserver"
    os.environ["HTTPS_ONLY"] = "0"
    os.environ["ENVIRONMENT"] = "development"
    os.environ["STRIPE_SECRET_KEY"] = "sk_test_fake"
    os.environ["STRIPE_PRICE_ID"] = "price_29"
    os.environ["STRIPE_ALUMNI_PRICE_ID"] = "price_10"
    os.environ["STRIPE_WEBHOOK_SECRET"] = "whsec_fake"
    from app.db import init_db, get_db
    init_db(str(ROOT / "app" / "schema.sql"))
    from fastapi.testclient import TestClient
    import app.main as M
    from app.main import app
    ORIGIN = {"Origin": "http://testserver"}

    calls = {"get": [], "post": []}
    SUB = {"id": "sub_123", "schedule": None,
           "items": {"data": [{"current_period_end": 1893456000}]}}

    class FakeResp:
        def __init__(self, payload): self._p = payload
        def raise_for_status(self): pass
        def json(self): return self._p

    def fake_get(url, **kw):
        calls["get"].append(url)
        return FakeResp(SUB)

    def fake_post(url, **kw):
        calls["post"].append((url, kw.get("data") or {}))
        return FakeResp({"id": "sch_123"})

    def stripe_post(client, payload):
        raw = json.dumps(payload).encode()
        ts = str(int(time.time()))
        sig = hmac.new(b"whsec_fake", f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()
        return client.post("/webhooks/stripe", content=raw,
                           headers={"Stripe-Signature": f"t={ts},v1={sig}"})

    with TestClient(app) as client:
        client.post("/registro", headers=ORIGIN, data={
            "name": "Alumno Stripe", "email": "alumno@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"})

        checkout = {"id": "evt_1", "type": "checkout.session.completed",
                    "data": {"object": {"id": "cs_1", "payment_status": "paid",
                                        "client_reference_id": "1", "subscription": "sub_123",
                                        "payment_intent": "pi_1", "amount_total": 2900,
                                        "currency": "usd", "metadata": {"kind": "principal"}}}}
        with patch.object(M.httpx, "get", fake_get), patch.object(M.httpx, "post", fake_post):
            r = stripe_post(client, checkout)
        assert r.status_code == 200, r.text
        # Se creó el schedule con fase 29 hasta fin de periodo y fase 10 después
        sched = [c for c in calls["post"] if "subscription_schedules" in c[0]]
        assert len(sched) == 1, calls["post"]
        form = sched[0][1]
        assert form["subscription"] == "sub_123"
        assert form["phases[0][items][0][price]"] == "price_29"
        assert form["phases[0][end_date]"] == "1893456000"
        assert form["phases[1][items][0][price]"] == "price_10"
        with get_db() as c:
            u = c.execute("SELECT sub_status, sub_id FROM users WHERE id=1").fetchone()
        assert u["sub_status"] == "active" and u["sub_id"] == "sub_123"

        # Idempotencia: si ya tiene schedule, no se crea otro
        SUB["schedule"] = "sch_123"
        calls["post"].clear()
        checkout2 = dict(checkout, id="evt_2")
        with patch.object(M.httpx, "get", fake_get), patch.object(M.httpx, "post", fake_post):
            r = stripe_post(client, checkout2)
        assert r.status_code == 200
        assert not [c for c in calls["post"] if "subscription_schedules" in c[0]]

        # Renovación a 10 USD de la suscripción principal -> kind 'principal'
        invoice = {"id": "evt_3", "type": "invoice.paid",
                   "data": {"object": {"id": "in_2", "subscription": "sub_123",
                                       "payment_intent": "pi_2", "amount_paid": 1000,
                                       "currency": "usd", "billing_reason": "subscription_cycle",
                                       "lines": {"data": [{"price": {"id": "price_10"}}]}}}}
        r = stripe_post(client, invoice)
        assert r.status_code == 200, r.text
        with get_db() as c:
            pay = c.execute("SELECT kind, amount FROM payments WHERE invoice_id='pi_2'").fetchone()
            assert pay and pay["kind"] == "principal" and pay["amount"] == 1000, dict(pay) if pay else None
            u = c.execute("SELECT alumni_until, sub_status FROM users WHERE id=1").fetchone()
            assert u["alumni_until"] is None and u["sub_status"] == "active"

        # Factura a 10 USD de OTRA suscripción (alumni separada) -> kind 'alumni'
        invoice2 = {"id": "evt_4", "type": "invoice.paid",
                    "data": {"object": {"id": "in_3", "subscription": "sub_alumni",
                                        "payment_intent": "pi_3", "amount_paid": 1000,
                                        "currency": "usd", "billing_reason": "subscription_cycle",
                                        "customer_email": "alumno@example.com",
                                        "lines": {"data": [{"price": {"id": "price_10"}}]}}}}
        r = stripe_post(client, invoice2)
        assert r.status_code == 200, r.text
        with get_db() as c:
            pay = c.execute("SELECT kind FROM payments WHERE invoice_id='pi_3'").fetchone()
            assert pay and pay["kind"] == "alumni", dict(pay) if pay else None

        # --- Prueba de conexión con Stripe (panel admin) ---
        client.post("/salir", headers=ORIGIN)
        client.post("/registro", headers=ORIGIN, data={
            "name": "Admin Stripe", "email": "admin@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"})

        class FakeResp2:
            def __init__(self, payload, status=200): self._p, self.status_code = payload, status
            def raise_for_status(self):
                if self.status_code >= 400: raise M.httpx.HTTPStatusError("err", request=None, response=self)
            def json(self): return self._p

        def fake_get2(url, **kw):
            if url.endswith("/balance"):
                return FakeResp2({"available": []})
            if url.endswith("/prices/price_29"):
                return FakeResp2({"unit_amount": 2900, "currency": "usd", "recurring": {"interval": "month"}})
            if url.endswith("/prices/price_10"):
                return FakeResp2({"unit_amount": 1000, "currency": "usd", "recurring": {"interval": "month"}})
            return FakeResp2({}, 404)

        with patch.object(M.httpx, "get", fake_get2):
            r = client.post("/admin/stripe/probar", headers=ORIGIN, follow_redirects=False)
        assert r.status_code == 303
        adm = client.get("/admin/panel")
        assert "Clave válida (prueba (test))" in adm.text and "29 USD month" in adm.text
        assert "Pagos recientes" in adm.text

        # Precio inexistente en el modo de la clave -> detectado
        def fake_get3(url, **kw):
            if url.endswith("/balance"):
                return FakeResp2({"available": []})
            return FakeResp2({}, 404)
        with patch.object(M.httpx, "get", fake_get3):
            client.post("/admin/stripe/probar", headers=ORIGIN, follow_redirects=False)
        adm = client.get("/admin/panel")
        assert "no existe en modo prueba (test)" in adm.text

        # Precio de pago único (no recurrente) -> detectado
        def fake_get4(url, **kw):
            if url.endswith("/balance"):
                return FakeResp2({"available": []})
            if url.endswith("/prices/price_29"):
                return FakeResp2({"unit_amount": 2900, "currency": "usd", "recurring": None})
            return FakeResp2({}, 404)
        with patch.object(M.httpx, "get", fake_get4):
            client.post("/admin/stripe/probar", headers=ORIGIN, follow_redirects=False)
        adm = client.get("/admin/panel")
        assert "no recurrente" in adm.text

print("OK: schedule 29 -> 10 USD creado e idempotente; renovación principal a 10 USD clasificada como principal; alumni separada como alumni; prueba de conexión Stripe OK y detecta precio inexistente")

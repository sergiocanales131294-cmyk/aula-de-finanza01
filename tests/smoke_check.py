"""Pruebas locales de humo. Ejecutar: python tests/smoke_check.py"""
import json, os, sys, tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.kokoro_preview import first_sentences, lesson_sample

class LandingStructureCheck(HTMLParser):
    def __init__(self):
        super().__init__(); self.stack = []; self.about_inside_lp = False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section" and attrs.get("id") == "nosotros":
            self.about_inside_lp = any(t == "div" and "lp" in d.get("class", "").split() for t, d in self.stack)
        if tag not in {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}:
            self.stack.append((tag, attrs))
    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                self.stack = self.stack[:i]
                break
assert first_sentences("Una frase. Dos! Tres?", 2) == "Una frase. Dos!"
assert lesson_sample(1, 1, 2).startswith("¡Bienvenido al capítulo 1 del módulo 1 de Aula de Finanzas!")
assert json.loads((ROOT / "app/content/m01/l01.json").read_text(encoding="utf-8"))["steps"][0]["board"].startswith("<div class='big' data-at='0'>Cómo funciona tu dinero</div>")
from tools.generate_lesson_audio import batches, clip_name, parse_steps, split_sentences, step_specs, token_budget
assert split_sentences("Primera frase. Otra más, y sigue! ¿Una pregunta? Sí.") == ["Primera frase.", "Otra más, y sigue!", "¿Una pregunta?", "Sí."]
assert split_sentences("El saldo subió 1.5 puntos. Luego bajó 0.25.") == ["El saldo subió 1.5 puntos.", "Luego bajó 0.25."]
assert list(batches([(1, 1, "A."), (1, 2, "B."), (2, 1, "C.")], 2)) == [
    [(1, 1, "A."), (1, 2, "B.")], [(2, 1, "C.")]
]
assert token_budget("Uno.") == 96
assert token_budget("uno dos tres cuatro cinco seis siete ocho nueve diez once doce") == 144
assert token_budget("palabra " * 40) == 480
assert parse_steps(None) is None and parse_steps("all") is None
assert parse_steps("3") == [3] and parse_steps("1-3") == [1, 2, 3]
assert parse_steps("1,4,7-9") == [1, 4, 7, 8, 9]
assert step_specs(12, 4) == ["1-3", "4-6", "7-9", "10-12"]
assert step_specs(12, 2) == ["1-6", "7-12"]
assert step_specs(3, 4) == ["1", "2", "3"]
assert clip_name(2, 3) == "step02_phrase03.mp3"
try:
    list(batches([], 0))
    raise AssertionError("A zero-sized inference batch must be rejected.")
except ValueError:
    pass
try:
    parse_steps("0")
    raise AssertionError("Step numbers start at one.")
except ValueError:
    pass

with tempfile.TemporaryDirectory() as td:
    os.environ["DB_PATH"] = str(Path(td) / "smoke.db")
    os.environ["LESSON_AUDIO_DIR"] = str(Path(td) / "lesson_audio_private")
    os.environ["AUDIO_PIPELINE_TOKEN"] = "test-audio-pipeline-token"
    os.environ["GITHUB_TTS_DISPATCH_TOKEN"] = ""
    os.environ["SECRET_KEY"] = "smoke-test-secret-key-which-is-long-enough-123456"
    os.environ["ADMIN_EMAILS"] = "admin@example.com"
    os.environ["TEST_STUDENT_EMAIL"] = "prueba-estudiante@example.com"
    os.environ["APP_URL"] = "http://testserver"
    os.environ["HTTPS_ONLY"] = "0"
    os.environ["ENVIRONMENT"] = "development"
    os.environ["STRIPE_SECRET_KEY"] = "sk_test_fake"
    os.environ["STRIPE_PRICE_ID"] = "price_29"
    os.environ["STRIPE_WEBHOOK_SECRET"] = "whsec_fake"
    from app.db import init_db, get_db
    init_db(str(ROOT / "app" / "schema.sql"))
    with get_db() as conn:
        tables = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    required = {"users", "progress", "certs", "commissions", "site_content", "site_editors", "auth_attempts", "processed_events"}
    assert required <= tables, required - tables

    from fastapi.testclient import TestClient
    from app import main as main_module
    app = main_module.app
    for module_no in range(1, 6):
        for lesson_no in range(1, 11):
            published = main_module.lesson_data(module_no, lesson_no)
            assert published is not None, f"Falta M{module_no} clase {lesson_no}"
            assert len(published["steps"]) == 12 and len(published["questions"]) == 14
            official_title = main_module.CURSO[module_no - 1]["lessons"][lesson_no - 1]
            assert all("(integrador)" not in step["say"].lower() for step in published["steps"])
            assert published["steps"][0]["board"].startswith(f'<div class="big">{official_title}</div>'), (
                f"El encabezado de M{module_no}L{lesson_no} no usa el título oficial"
            )
            assert "..." not in published["steps"][0]["board"] and "…" not in published["steps"][0]["board"]
    for module_no in range(6, 11):
        for lesson_no in range(1, 11):
            assert main_module.lesson_data(module_no, lesson_no) is None, f"M{module_no}L{lesson_no} debe estar sin publicar"
    # Las pizarras de ejemplo deben mostrar relaciones y opciones como diagramas, no frases duplicadas.
    investment_board = main_module.lesson_data(3, 1)["steps"][1]["board"]
    assert '<div class="concepts">' in investment_board
    assert all(label in investment_board for label in ("Ahorro", "Inversión", "Especulación"))
    assert "Ejemplo:" not in investment_board
    investment_case = main_module.lesson_data(3, 1)["steps"][6]["board"]
    assert '<div class="case-branches">' in investment_case and "$300" in investment_case
    debt_case = main_module.lesson_data(1, 4)["steps"][10]["board"]
    assert all(label in debt_case for label in ("C$6,000", "24%", "C$10,000", "C$1,500", "Avalancha"))
    funnel_board = main_module.lesson_data(5, 2)["steps"][0]["board"]
    assert '<div class="flow">' in funnel_board and "compra" in funnel_board
    # Un override persistido antiguo no debe volver a mostrar un subtítulo como encabezado.
    stale = json.loads((ROOT / "app/content/m01/l08.json").read_text(encoding="utf-8"))
    stale["steps"][0]["board"] = stale["steps"][0]["board"].replace(
        "Metas financieras medibles", "Del deseo a una meta", 1
    )
    with get_db() as conn:
        conn.execute("INSERT OR REPLACE INTO lesson_overrides(key,data_json,published) VALUES(?,?,1)",
                     ("1-8", json.dumps(stale, ensure_ascii=False)))
    stale_override_result = main_module.lesson_data(1, 8)
    assert stale_override_result["steps"][0]["board"].startswith('<div class="big">Metas financieras medibles</div>')
    with get_db() as conn:
        conn.execute("DELETE FROM lesson_overrides WHERE key='1-8'")
    assert main_module._lesson_audio_phrases("El saldo subió 1.5 puntos. Luego bajó 0.25.") == ["El saldo subió 1.5 puntos.", "Luego bajó 0.25."]
    assert main_module.lesson_data(2, 1)["title"] == "Qué es el interés compuesto"
    assert main_module.lesson_data(3, 1)["title"] == "Qué es invertir y qué no es"
    assert main_module.lesson_data(4, 1)["title"] == "Economía de los productos digitales"
    assert main_module.lesson_data(5, 1)["title"] == "Modelo de negocio y flujo de caja"
    test_student = {"email": main_module.TEST_STUDENT_EMAIL, "test_access": 1,
                    "admin_suspended": 0, "sub_status": "none", "alumni_until": None,
                    "ends_at": None, "course_completed_at": None, "ref_window_until": None}
    assert main_module.is_test_student(test_student)
    assert main_module.is_active(test_student)
    assert main_module.can_open(test_student, set(), 10, 10)
    assert not main_module.ref_eligible(test_student)
    assert not main_module.is_active({**test_student, "admin_suspended": 1})
    with TestClient(app) as client:
        from unittest.mock import patch
        with patch.object(main_module, "AUDIO_PIPELINE_TOKEN", ""):
            assert client.post("/internal/audio-pipeline/reset-course").status_code == 404
        with (patch.object(main_module, "AUDIO_PIPELINE_TOKEN", "smoke-test"),
              patch.object(main_module, "_clear_lesson_audio") as clear_audio):
            reset = client.post("/internal/audio-pipeline/reset-course",
                                headers={"Authorization": "Bearer smoke-test"})
            assert reset.status_code == 200 and reset.json()["audio_lessons_cleared"] == 100
            assert reset.json()["overrides_cleared"] is True and clear_audio.call_count == 100
        assert client.get("/healthz").status_code == 200
        assert client.get("/terminos").status_code == 200
        assert client.get("/privacidad").status_code == 200
        home = client.get("/")
        assert home.status_code == 200 and "Ver clase de muestra gratis" in home.text
        structure = LandingStructureCheck(); structure.feed(home.text)
        assert structure.about_inside_lp, "La portada debe mantener sus secciones dentro del wrapper con estilos responsive"
        assert "sergiocanales131294@gmail.com" not in home.text
        assert 'class="mock"' in home.text and "/static/instructor.png" in home.text
        assert client.get("/static/instructor.png").status_code == 200
        assert client.get("/static/instructor-femenina.png").status_code == 200
        sample = client.get("/muestra")
        assert "/static/instructor.png" in sample.text
        assert 'id="instructorImage"' in sample.text and 'id="instructorLabel"' in sample.text
        assert sample.status_code == 200 and "Clase de muestra gratuita" in sample.text
        assert "Bienvenida: empieza a entender tu dinero" in sample.text and "Gastos fijos, variables y discrecionales" not in sample.text
        assert 'id="voiceSel"' not in sample.text
        assert 'class="voice-primary"' in sample.text and "Audio de clase" in sample.text
        assert "Respaldo automático del dispositivo" not in sample.text
        assert "DIO es la voz principal" not in sample.text and "Voz de respaldo del navegador" not in sample.text
        assert 'id="voiceTest" type="button">Probar audio</button>' in sample.text
        assert "Ver el texto de este paso" not in sample.text
        assert "Piper" not in sample.text and "s3-pro" not in sample.text
        lesson_js = client.get("/static/lesson.js").text
        # Toda la voz hablada debe venir de los clips del instructor, nunca de la síntesis del navegador.
        assert "speechSynthesis" not in lesson_js and "SpeechSynthesisUtterance" not in lesson_js
        assert "function startWithOpening" not in lesson_js
        assert 'mainBtn.onclick=toggle' in lesson_js
        assert "voiceTest" in lesson_js and "vozNavegador" not in lesson_js
        assert '"/api/audio/preview/"+(si+1)+"/"+(sk+1)' in lesson_js
        assert '"/api/audio/"+M+"/"+L+"/"+(si+1)+"/"+(sk+1)' in lesson_js
        assert "audioUnavailableKey=audioKey" in lesson_js
        assert "board-live" not in lesson_js
        lesson_css = client.get("/static/lesson.css").text
        assert "justify-content:flex-start;min-height:320px" in lesson_css
        assert "height:9rem;min-height:9rem;max-height:9rem" in lesson_css
        assert "No se usará la voz del navegador" not in lesson_js
        assert "El audio de esta frase no está disponible" in lesson_js
        assert "piper_entry.js" not in lesson_js and 'id="voiceConfirm"' not in sample.text
        assert "El navegador móvil no informa" not in lesson_js and "suena masculina" not in lesson_js
        assert client.get("/leccion/1/1", follow_redirects=False).status_code == 303
        assert client.get("/api/audio/1/1/1/1").status_code == 403
        # El navegador debe enviar Origin/Referer en peticiones mutables.
        assert client.post("/salir", follow_redirects=False).status_code == 403
        assert client.post("/salir", headers={"Origin": "http://testserver"}, follow_redirects=False).status_code == 303
        reg = client.post("/registro", headers={"Origin": "http://testserver"}, data={
            "name": "Administrador de Prueba", "email": "admin@example.com", "country": "Nicaragua",
            "password": "ClaveSegura123", "password2": "ClaveSegura123", "terms": "on"
        }, follow_redirects=False)
        assert reg.status_code == 303
        assert client.get("/", follow_redirects=False).headers["location"] == "/admin/panel"
        assert client.get("/suscribirse", follow_redirects=False).headers["location"] == "/admin/panel"
        assert client.get("/panel", follow_redirects=False).headers["location"] == "/admin/panel"
        admin_home = client.get("/admin/panel")
        assert admin_home.status_code == 200 and "Centro de operaciones" in admin_home.text
        admin_nav = admin_home.text.split("<nav class=\"top\">", 1)[1].split("</nav>", 1)[0]
        assert 'href="/admin/panel#usuarios"' in admin_nav and 'href="/admin/panel#pagos"' in admin_nav
        assert 'href="/admin/panel#soporte"' in admin_nav
        assert 'href="/muestra"' not in admin_nav and "Panel admin" not in admin_nav
        editor_page = client.get("/admin/editor")
        assert editor_page.status_code == 200 and "sectionsBuilder" in editor_page.text
        assert 'form="cmsForm" formaction="/admin/editor/guardar" name="intent" value="publish"' in editor_page.text
        import re, json, hmac, hashlib
        csrf = re.search(r'name="csrf" value="([^"]+)"', editor_page.text).group(1)
        # Audio de lección guardado fuera de /media: administración puede cargarlo,
        # alumnos autorizados lo reciben por endpoint con control de acceso.
        fake_mp3 = b"ID3test-audio"
        audio_upload = client.post("/admin/audio/1/1/1", headers={"Origin": "http://testserver"},
                                   data={"csrf": csrf}, files={"audio": ("clase.mp3", fake_mp3, "audio/mpeg")})
        assert audio_upload.status_code == 200 and audio_upload.json()["size_bytes"] == len(fake_mp3)
        protected_audio = client.get("/api/audio/1/1/1")
        assert protected_audio.status_code == 200 and protected_audio.content == fake_mp3
        assert protected_audio.headers["cache-control"] == "private, no-store"
        assert protected_audio.headers["content-type"].startswith("audio/mpeg")
        assert client.get("/media/m01/l01/step01.mp3").status_code == 404
        assert client.get("/internal/audio-pipeline/source/1/1").status_code == 404
        pipeline_headers = {"Authorization": "Bearer test-audio-pipeline-token"}
        source_response = client.get("/internal/audio-pipeline/source/1/1", headers=pipeline_headers)
        assert source_response.status_code == 200 and source_response.json()["steps"][0]["say"].startswith("¡Bienvenido al capítulo 1 del módulo 1 de Aula de Finanzas!")
        assert source_response.json()["audio_storage_format"] == "phrase-sha256-v1"
        pipeline_upload = client.post("/internal/audio-pipeline/audio/1/1/1", headers={
            **pipeline_headers, "Content-Type": "audio/mpeg"}, content=fake_mp3)
        assert pipeline_upload.status_code == 200
        # Una subida sin hash simula un runner viejo: queda aislada y no puede sonar como el texto actual.
        legacy_phrase_upload = client.post("/internal/audio-pipeline/audio/1/1/1/1", headers={
            **pipeline_headers, "Content-Type": "audio/mpeg"}, content=fake_mp3)
        assert legacy_phrase_upload.status_code == 200
        assert client.get("/api/audio/1/1/1/1").status_code == 404
        source_payload = source_response.json()
        first_phrase = main_module._lesson_audio_phrases(source_payload["steps"][0]["say"])[0]
        first_digest = hashlib.sha256(first_phrase.encode("utf-8")).hexdigest()
        stale_digest_upload = client.post("/internal/audio-pipeline/audio/1/1/1/1", headers={
            **pipeline_headers, "Content-Type": "audio/mpeg", "X-Audio-Text-SHA256": "0" * 64}, content=fake_mp3)
        assert stale_digest_upload.status_code == 409
        phrase_upload = client.post("/internal/audio-pipeline/audio/1/1/1/1", headers={
            **pipeline_headers, "Content-Type": "audio/mpeg", "X-Audio-Text-SHA256": first_digest}, content=fake_mp3)
        assert phrase_upload.status_code == 200
        assert client.get("/api/audio/1/1/1/1").status_code == 200
        # Progreso visible y reanudable: solo se consideran existentes los clips de la revisión de texto actual.
        clips_before = client.get("/internal/audio-pipeline/clips/1/1", headers=pipeline_headers)
        assert clips_before.status_code == 200 and clips_before.json()["storage"] == "local"
        assert clips_before.json()["clips"] == ["step01_phrase01.mp3"]
        assert len(source_payload["expected_clips"]) > 50
        assert source_payload["expected_clips"][0] == "step01_phrase01.mp3"
        assert client.get("/internal/audio-pipeline/clips/1/1").status_code == 404
        assert client.get("/healthz").json()["audio_storage"] == "local"
        # R2 a medias no debe caer en silencio al disco local: se reporta como incompleto.
        os.environ["R2_BUCKET_NAME"] = "bucket-sin-credenciales"
        try:
            assert client.get("/healthz").json()["audio_storage"] == "incomplete"
            assert client.get("/internal/audio-pipeline/clips/1/1",
                              headers=pipeline_headers).status_code == 503
        finally:
            os.environ.pop("R2_BUCKET_NAME")
        assert client.get("/healthz").json()["audio_storage"] == "local"
        source_lesson = main_module.lesson_data(1, 1)
        expected_phrase_count = 0
        for step_number, step_data in enumerate(source_lesson["steps"], start=1):
            for phrase_number, phrase_text in enumerate(main_module._lesson_audio_phrases(step_data["say"]), start=1):
                clip_path = main_module._lesson_audio_phrase_path(1, 1, step_number, phrase_number, phrase_text)
                clip_path.parent.mkdir(parents=True, exist_ok=True)
                clip_path.write_bytes(fake_mp3)
                expected_phrase_count += 1
        legacy_clip = main_module._lesson_audio_path(1, 1, 1)
        legacy_clip.parent.mkdir(parents=True, exist_ok=True)
        legacy_clip.write_bytes(fake_mp3)
        complete_response = client.post("/internal/audio-pipeline/complete/1/1", headers=pipeline_headers)
        assert complete_response.status_code == 200
        assert complete_response.json()["clips"] == expected_phrase_count and not legacy_clip.exists()
        public_preview_audio = client.get("/api/audio/preview/1/1")
        assert public_preview_audio.status_code == 200 and public_preview_audio.content == fake_mp3
        assert public_preview_audio.headers["cache-control"] == "no-store"
        assert client.get("/api/audio/preview/5/1").status_code == 404
        save = client.post("/admin/editor/guardar", headers={"Origin": "http://testserver"}, data={
            "csrf": csrf, "hero_title": "Landing de prueba", "hero_subtitle": "Descripción de prueba",
            "hero_cta": "Entrar", "announcement": "Aviso", "about_title": "Presentación",
            "about_text": "Texto de presentación", "image_url": "", "theme_accent": "#c69b45",
            "sections_json": json.dumps([{"title":"Sección de prueba","text":"Texto de prueba","image_url":"","button_text":"","button_url":""}])
        }, follow_redirects=False)
        assert save.status_code == 303
        pub = client.post("/admin/editor/guardar", headers={"Origin": "http://testserver"}, data={
            "csrf": csrf, "hero_title": "Landing publicada", "hero_subtitle": "Descripción publicada",
            "hero_cta": "Entrar", "announcement": "Aviso", "about_title": "Presentación",
            "about_text": "Texto publicado", "image_url": "", "theme_accent": "#c69b45",
            "sections_json": json.dumps([{"title":"Sección publicada","text":"Texto publicado","image_url":"","button_text":"","button_url":""}]),
            "testimonials_json": "[]", "faqs_json": "[]", "intent": "publish"
        }, follow_redirects=False)
        assert pub.status_code == 303 and pub.headers["location"] == "/admin/editor?publicado=1"
        assert client.get("/", follow_redirects=False).headers["location"] == "/admin/panel"
        with TestClient(app) as visitor:
            assert "Sección publicada" in visitor.get("/").text and "Landing publicada" in visitor.get("/").text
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
        import time
        def stripe_post(payload):
            raw = json.dumps(payload).encode()
            ts = str(int(time.time()))
            sig = hmac.new(b"whsec_fake", f"{ts}.".encode() + raw, hashlib.sha256).hexdigest()
            return client.post("/webhooks/stripe", content=raw, headers={"Stripe-Signature": f"t={ts},v1={sig}"})
        payload = {"id": "evt_test_1", "type": "checkout.session.completed",
                   "data": {"object": {"id": "cs_test_1", "payment_status": "paid",
                                       "client_reference_id": "1", "subscription": "sub-test-1",
                                       "payment_intent": "pi_test_1", "amount_total": 2900,
                                       "currency": "usd", "metadata": {"kind": "principal"}}}}
        wh = stripe_post(payload)
        assert wh.status_code == 200
        duplicate = stripe_post(payload)
        assert duplicate.json().get("duplicate") is True
        with get_db() as conn:
            u = conn.execute("SELECT sub_status,sub_id FROM users WHERE email='admin@example.com'").fetchone()
        assert u["sub_status"] == "active" and u["sub_id"] == "sub-test-1"
        assert client.get("/curso", follow_redirects=False).status_code == 200
        with TestClient(app) as student:
            student_reg = student.post("/registro", headers={"Origin": "http://testserver"}, data={
                "name":"Alumno de Prueba", "email":main_module.TEST_STUDENT_EMAIL, "country":"Nicaragua",
                "password":"ClaveSegura123", "password2":"ClaveSegura123", "terms":"on"
            }, follow_redirects=False)
            assert student_reg.status_code == 303
            assert student.get("/api/audio/1/1/1").status_code == 403
            subscribe_page = student.get("/suscribirse")
            assert subscribe_page.status_code == 200 and "Los pagos se están habilitando" in subscribe_page.text
            assert "Completar mi compra" in subscribe_page.text and "Mi curso" not in subscribe_page.text
            assert 'action="/pagar/stripe"' not in subscribe_page.text
            assert student.post("/pagar/stripe", headers={"Origin":"http://testserver"}, follow_redirects=False).status_code == 503
            with get_db() as conn:
                test_id = conn.execute("SELECT id FROM users WHERE email=?", (main_module.TEST_STUDENT_EMAIL,)).fetchone()["id"]
            detail = client.get(f"/admin/usuario/{test_id}")
            assert detail.status_code == 200 and "Habilitar curso completo para pruebas" in detail.text
            enabled = client.post(f"/admin/usuario/{test_id}/acceso-prueba", headers={"Origin":"http://testserver"},
                                  data={"enabled":"1"}, follow_redirects=False)
            assert enabled.status_code == 303
            test_course = student.get("/curso")
            assert test_course.status_code == 200 and "Cuenta de prueba" in test_course.text
            lesson_page = student.get("/leccion/10/10", follow_redirects=False)
            assert lesson_page.status_code == 303 and lesson_page.headers["location"] == "/curso"
            assert main_module.lesson_data(10, 10) is None
            assert student.get("/admin/panel", follow_redirects=False).headers["location"] == "/curso"
print("OK: esquema, health check, landing, muestra pública limitada, aula privada, CSRF de origen, registro, CMS, subida de imagen, pagos bloqueados sin datos/configuración legal, webhook HMAC e idempotencia")

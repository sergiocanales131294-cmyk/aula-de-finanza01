# Audio privado de lecciones: generación automática

Render ya tiene un disco persistente de 1 GB montado en `/data`. Los MP3 se guardan en `/data/lesson_audio`, fuera de `/media` y `/static`; no quedan expuestos como archivos públicos. Para desarrollo local, la ruta predeterminada es `/tmp/aula-lesson-audio`.

## Flujo automático

1. Al guardar o publicar una clase en **Admin → Contenido**, la app envía a GitHub Actions solo los números de módulo y clase.
2. El runner se autentica contra los endpoints internos de Render, obtiene el guion vigente sin colocarlo en el evento público, y genera un MP3 por paso con Pocket TTS en español usando NAGI como referencia.
3. Los MP3 se cargan al disco persistente de Render mediante un token de pipeline.
4. Los MP3 quedan preparados en almacenamiento privado. La integración con el reproductor del curso no está activada y requiere una decisión explícita sobre el uso de la voz generada.

El estudiante no necesita cuenta de Hugging Face ni ejecuta TTS. La síntesis ocurre en el runner al guardar la clase y no usa una API comercial de generación de voz.

## Configuración de secretos

No copies valores de tokens a este archivo, a issues ni al chat. Tras desplegar esta PR, configura:

### En Render

- `AUDIO_PIPELINE_TOKEN`: valor aleatorio largo de uso exclusivo para autenticar las llamadas Actions ↔ Render.
- `GITHUB_TTS_DISPATCH_TOKEN`: token fino de GitHub con permiso de escritura `Contents` únicamente para este repositorio, usado por Render para disparar el workflow al guardar contenido.
- `LESSON_AUDIO_DIR` ya queda configurado por `render.yaml` como `/data/lesson_audio`.

### En GitHub Actions

- Secret `AUDIO_PIPELINE_TOKEN`: exactamente el mismo valor que en Render.
- Secret `HF_TOKEN`: token con lectura autorizada del checkpoint de clonación de Pocket TTS. Verifica que exista y tenga acceso vigente antes de ejecutar el workflow; un trabajo anterior falló porque faltaba.
- Variable `RENDER_APP_URL`: URL base HTTPS del servicio Render, sin barra final.

El token de despacho de GitHub se guarda solo en Render, no en GitHub Actions. El workflow nunca sube MP3 como artefacto al repositorio público.

## Generación inicial y clases futuras

Después del despliegue y de completar los secretos, ejecuta **Actions → Generate private lesson audio → Run workflow** con módulo `1`, clase `1`. Guardará un MP3 privado por cada uno de sus pasos. Los siguientes guardados/publicaciones desde **Admin → Contenido** activarán la generación automáticamente. También se puede lanzar un trabajo manual por módulo/clase.

No hacen falta los 100 guiones para crear la infraestructura ni para generar la clase 1. Para que las otras clases tengan audio, debe existir su guion completo y publicarse desde el administrador. Los MP3 no se guardan en el Git público ni en artefactos temporales de Actions.

## Seguridad y capacidad

- `GET /api/audio/{module}/{lesson}/{step}` requiere cuenta activa y permiso de acceso a esa clase; responde `Cache-Control: private, no-store`.
- `POST /admin/audio/{module}/{lesson}/{step}` es una ruta de carga manual protegida por sesión, rol de administrador y CSRF.
- `/internal/audio-pipeline/*` requiere el token compartido y no forma parte de la interfaz pública.
- Cada MP3 tiene un límite de 20 MB. El disco persistente actual es de 1 GB y también contiene base de datos y otros archivos; se debe revisar su uso antes de sintetizar las 100 clases. Si no alcanza, ampliar el disco o migrar a almacenamiento de objetos privado.
- Las voces generadas respetan las condiciones del modelo y requieren consentimiento para clonar la voz de referencia.

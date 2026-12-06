# Audio de lecciones: generación y reproducción

Render tiene un disco persistente de 1 GB montado en `/data`. El audio completo del curso se guarda en `/data/lesson_audio`, fuera de `/media` y `/static`; las clases completas requieren una cuenta activa con acceso. Para desarrollo local, la ruta predeterminada es `/tmp/aula-lesson-audio`.

## Voz y sincronización

- La voz de referencia vigente es **DIO**, tomada del archivo de muestra ya disponible en la rama principal. No usar NAGI en nuevas generaciones.
- Pocket TTS genera un clip por frase, a 64 kbps mono. El reproductor reproduce cada frase con su texto correspondiente, evitando el desfase de mapear una grabación larga a subtítulos por duración aproximada.
- Si un clip aún no existe o no carga, se conserva la voz española local del navegador como respaldo.

## Muestra pública

El propietario autorizó que el audio aparezca en la página pública `/muestra`. La ruta pública entrega solamente las frases de los cuatro pasos mostrados en esa muestra. Los clips completos de los pasos restantes y las demás lecciones siguen protegidos por autenticación y acceso al curso. El audio público de la muestra puede ser escuchado y capturado por cualquier visitante.

## Generación

1. Al guardar o publicar una clase en **Admin → Contenido**, la app envía a GitHub Actions solo el módulo y el número de clase.
2. El runner obtiene el guion vigente desde Render, genera clips DIO frase por frase y los carga al disco persistente mediante los endpoints internos autenticados.
3. Al terminar, la app verifica que estén todos los clips esperados y limpia los archivos antiguos de esa lección.
4. También se puede ejecutar **Actions → Generate private lesson audio → Run workflow** para módulo y clase concretos.

Las clases deben tener contenido y guion completo antes de generar el audio. No hace falta tener escritos los 100 guiones para generar una clase existente. No se suben los MP3 generados a GitHub ni a artefactos de Actions.

## Configuración

### En Render

- `LESSON_AUDIO_DIR=/data/lesson_audio` queda definido en `render.yaml`.
- `AUDIO_PIPELINE_TOKEN` autentica las llamadas entre Actions y Render.
- `GITHUB_TTS_DISPATCH_TOKEN` permite a Render disparar el evento `repository_dispatch` al guardar contenido.

### En GitHub Actions

- Secret `AUDIO_PIPELINE_TOKEN`: mismo valor que en Render.
- Secret `HF_TOKEN`: acceso vigente de lectura al checkpoint de Pocket TTS.
- Variable `RENDER_APP_URL`: URL HTTPS de Render sin barra final.

No compartir valores de tokens en chat, issues o archivos del repositorio.

## Seguridad y capacidad

- `GET /api/audio/{module}/{lesson}/{step}/{phrase}` exige cuenta activa y permiso para abrir esa lección; responde `Cache-Control: private, no-store`.
- `GET /api/audio/preview/{step}/{phrase}` es público y está limitado a los cuatro pasos de muestra aprobados.
- `/internal/audio-pipeline/*` requiere el token compartido.
- Cada archivo tiene un límite de carga de 20 MB. El disco de 1 GB también contiene la base de datos y otros archivos; revisar su uso antes de generar muchas clases. Si no alcanza, ampliar el disco o migrar a almacenamiento de objetos privado.
- La generación ocurre en GitHub Actions y no usa una API comercial de generación de voz.

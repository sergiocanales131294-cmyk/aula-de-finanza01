# Audio de lecciones: generación y reproducción

Los audios se guardan en un bucket privado de Cloudflare R2 cuando se configuran sus credenciales. En desarrollo o cuando R2 no está configurado, se usa `LESSON_AUDIO_DIR` local. Las clases completas requieren una cuenta activa con acceso; el bucket nunca se publica directamente.

## Voz y sincronización

- La voz de referencia es **DIO**, tomada del archivo de muestra disponible en la rama principal.
- La generación usa Qwen3-TTS Base (0.6B), modelo abierto con soporte para español. Extrae la identidad de DIO de la muestra con el modo de *speaker embedding* (sin forzar una transcripción de referencia); corre aislado en GitHub Actions y no usa una API comercial.
- El decodificador limita tokens en función de las palabras de cada oración y genera clips en lotes pequeños; así se evitan ciclos abiertos excesivos en el runner CPU sin cortar el audio normal.
- La generación es lenta: en el runner CPU estándar de GitHub (2 vCPU) tardó más de 30 minutos sin pasar del primer lote de una clase de 122 clips. Por eso el flujo ahora es **reanudable**: cada clip se sube a Render/R2 en el momento en que se genera, los jobs se reparten por rangos de pasos en paralelo y una nueva ejecución omite lo ya guardado.
- Se genera un clip por oración, sin separar cada coma en otro archivo; el reproductor muestra la oración correspondiente mientras suena para reducir cortes y pausas artificiales.
- El audio completo del curso permanece privado. Si un clip falta o no se puede reproducir, el reproductor detiene la narración y no sustituye DIO por una voz del navegador.

## Muestra pública

El propietario autorizó audio generado en `/muestra`. La ruta pública entrega solamente las oraciones de los cuatro pasos mostrados. Los demás pasos de la clase y las otras lecciones siguen protegidos por autenticación y acceso al curso. El audio de muestra puede ser escuchado y capturado por cualquier visitante.

## Generación

1. Al guardar o publicar una clase en **Admin → Contenido**, la app envía a GitHub Actions solo el módulo y número de clase.
2. El workflow consulta `GET /internal/audio-pipeline/clips/{m}/{l}` (qué clips existen y en qué almacenamiento: `r2` o `local`), reparte los pasos entre 1–4 jobs (`shards`) y cada job genera y sube **al momento** los clips de su rango, omitiendo los que ya existen.
3. Cada job se detiene de forma ordenada a los ~105 minutos y escribe un resumen en la página del run: clips completos, faltantes y almacenamiento real. Una nueva ejecución continúa donde quedó.
4. El job final `Verify and publish the lesson audio` cuenta los clips: si están todos, llama a `/internal/audio-pipeline/complete` para borrar los clips obsoletos; si faltan, avisa cuántos quedan.
5. También se puede ejecutar **Actions → Generate private lesson audio → Run workflow** con el módulo, la clase, unos pasos concretos (`steps`: `all`, `3`, `1-4`) y el número de jobs en paralelo (`shards`).

El guion completo debe existir antes de generar audio. No se suben los MP3 generados al repositorio ni a artefactos de Actions.

## Configuración

### En Render

- Configura `R2_ACCOUNT_ID` (o `R2_ENDPOINT_URL`), `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` y `R2_BUCKET_NAME` con los datos del bucket privado de Cloudflare R2. La aplicación usa el endpoint S3 de la cuenta y mantiene la entrega protegida mediante sus rutas autenticadas.
- `GET /healthz` informa el campo `audio_storage`: `r2` (todo configurado), `incomplete` (faltan credenciales) o `local` (no hay R2 y se usa el disco de `/data`).
- `LESSON_AUDIO_DIR` queda como almacenamiento local de respaldo para desarrollo; con las cuatro variables R2 presentes, los MP3 se guardan y leen desde R2.
- `AUDIO_PIPELINE_TOKEN` autentica las llamadas entre Actions y Render.
- `GITHUB_TTS_DISPATCH_TOKEN` permite a Render disparar el evento `repository_dispatch` al guardar contenido.

### En GitHub Actions

- Secret `AUDIO_PIPELINE_TOKEN`: mismo valor que en Render.
- Variable `RENDER_APP_URL`: URL HTTPS de Render sin barra final.
- El checkpoint Qwen3-TTS es público; ya no requiere el secreto `HF_TOKEN` para la generación.

## Diagnóstico rápido

- `curl -s https://TU-APP.onrender.com/healthz` → revisa `audio_storage`. Si dice `local` o `incomplete`, el audio no irá a R2 aunque el bucket exista.
- En la página del run de Actions, el resumen muestra **clips completos / esperados** y el número de clips que generó cada job.
- Un job de generación que muestra `Generate and upload sentence clips` durante horas con el log vacío es normal en parte: la salida del script se agrupa al terminar el paso. Si el job se cancela, no se pierde lo ya subido (`--skip-existing`).

## Seguridad y capacidad

- `GET /api/audio/{module}/{lesson}/{step}/{phrase}` exige cuenta activa y permiso para abrir esa lección; responde `Cache-Control: private, no-store`.
- `GET /api/audio/preview/{step}/{phrase}` es público y está limitado a los cuatro pasos de muestra aprobados.
- `/internal/audio-pipeline/*` requiere el token compartido.
- Cada archivo tiene un límite de carga de 20 MB. El disco de 1 GB también contiene la base de datos y otros archivos; revisar su uso antes de generar muchas clases.

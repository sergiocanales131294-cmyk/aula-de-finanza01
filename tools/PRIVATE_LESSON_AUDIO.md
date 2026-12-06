# Almacenamiento privado para audio de clases

Render ya tiene un disco persistente de 1 GB montado en `/data`. Los audios se guardan en `/data/lesson_audio`, fuera de `/media` y no están montados como archivos estáticos públicos. Para desarrollo local, la ruta predeterminada es `/tmp/aula-lesson-audio`.

## Seguridad y rutas

- Los MP3 se guardan con nombres determinísticos por módulo, clase y paso: `m01/l01/step01.mp3`.
- `POST /admin/audio/{module}/{lesson}/{step}` acepta MP3 de hasta 20 MB y solo permite cargar a una cuenta administradora con sesión y token CSRF.
- `GET /api/audio/{module}/{lesson}/{step}` transmite el MP3 solo a una cuenta con acceso activo a esa clase. Responde `private, no-store`; no incluye URL pública del archivo.
- El directorio no debe añadirse a `/media`, a `/static` ni al repositorio. El disco persiste entre despliegues de Render mientras exista el servicio/disco.

## Alcance actual

El directorio se crea al arrancar y la ruta privada está preparada, pero aún no hay audios cargados ni el reproductor solicita esta ruta. El límite de almacenamiento actual es el disco de 1 GB definido en `render.yaml`; antes de cargar 100 clases habrá que medir el espacio disponible y usar MP3 comprimido. Si no alcanza, se amplía el disco o se migra a un bucket privado.

No hacen falta los 100 guiones para preparar la carpeta y probar el control de acceso. Sí hacen falta los textos completos para sintetizar todas las clases. El artefacto de GitHub Actions es solo temporal y no sirve como almacenamiento del curso.

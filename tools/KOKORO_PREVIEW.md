# Kokoro: prueba aislada, sin cambios al reproductor

Esta prueba genera un WAV corto desde la primera narración de una clase. **No cambia la web, no agrega dependencias al Docker de producción, no contacta Fish Audio y no toca el selector actual.** El modelo se carga solo si se ejecuta este programa, en un entorno de Python separado, y el audio va por defecto al directorio temporal del sistema.

Kokoro ofrece voces españolas predefinidas, entre ellas `em_alex` y `em_santa` (masculinas) y `ef_dora` (femenina). No clona la voz Elite de Fish Audio. Las voces requieren descargar el modelo la primera vez; eso no consume créditos de una API, pero sí datos y CPU del equipo que hace la prueba.

## Prueba en una computadora

Requiere Python 3.10+ y eSpeak NG instalado en el sistema. En Windows, instala eSpeak NG por separado antes de crear el entorno; no uses el teléfono para generar.

```bash
python -m venv ../aula-kokoro-preview-env
# Windows PowerShell:
..\aula-kokoro-preview-env\Scripts\Activate.ps1
# macOS/Linux:
source ../aula-kokoro-preview-env/bin/activate
python -m pip install -r tools/requirements-kokoro-preview.txt
python tools/kokoro_preview.py --voice em_alex
python tools/kokoro_preview.py --voice ef_dora
```

Cada ejecución crea un WAV temporal de dos frases de la lección 1. Para elegir otra lección usa `--module 2 --lesson 3`. Para un destino explícito, añade `--output ruta/voz.wav`.

## Lo que sigue solo después de escuchar la prueba

No se instala Kokoro en Render en esta etapa: la configuración actual del servicio declara 512 MB de RAM, así que cargar un modelo dentro del proceso web sin medirlo podría reiniciar o degradar la plataforma. Primero hay que comparar las dos muestras en una computadora y luego medir memoria y tiempo en un entorno aislado. Si la calidad convence, la siguiente fase será generar/cachear audio estático y probar la reproducción con fallback a la voz actual; no se reemplazará el reproductor hasta validar ese flujo.

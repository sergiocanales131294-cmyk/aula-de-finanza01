# NAGI: muestra en la nube mediante GitHub Actions

La prueba genera un WAV de voz en español con el MP3 NAGI como referencia. **No cambia el reproductor ni el código de producción, y no usa una API comercial de voz.** La inferencia corre en un runner temporal de GitHub Actions. Como este repositorio es público, el workflow no sube el audio generado como artefacto para no exponerlo. En repositorios privados, el artefacto temporal se conserva siete días; eso no sustituye al almacenamiento privado y permanente requerido por el curso.

## Revisión preliminar de la referencia

El MP3 ubicado en la raíz de `main` es `Nagi-2026-12-06-09-06-Un-arreglo-de-pago-[emphasis]-NUNCA-debe-ser-la.mp3` (293,475 bytes; blob `07a17a983f41ba284b12a512e7f5720312f2fe4a`). Decodifica a unos **18.34 s**, mono, 44.1 kHz y 128 kbit/s. El pico medido fue aproximadamente **−3.8 dBFS**, sin clipping digital, y el RMS global aproximadamente **−21.6 dBFS**. La documentación de clonación de Voicebox recomienda 10–30 segundos, así que la duración está dentro de ese rango; esto no confirma por sí solo la limpieza ni la calidad percibida.

## Requisito de acceso al modelo

Pocket TTS pide acceso al checkpoint de clonación. Antes de ejecutar el flujo:

1. Acepta las condiciones del modelo oficial de Pocket TTS en Hugging Face y crea allí un token de solo lectura.
2. En GitHub, abre **Settings → Secrets and variables → Actions → New repository secret** y guárdalo como `HF_TOKEN`.
3. **No pegues el token en el código, en un issue ni en el chat.** El workflow solo lo pasa como secreto al proceso de inferencia; no lo imprime.

GitHub Actions descarga el modelo y dependencias, procesa el MP3 en un runner temporal y sube el WAV como artefacto de la ejecución; el acceso al artefacto sigue los permisos del repositorio. No se envían NAGI ni el texto a una API de generación externa. Los logs de Actions pueden incluir metadatos habituales de la ejecución; el workflow no imprime el token. La descarga de dependencias/modelo usa transferencia de datos y el workflow consume la cuota/minutos disponibles de GitHub Actions. El modelo se descarga desde Hugging Face; revisa sus condiciones antes de habilitar el secreto.

## Ejecutar y escuchar

El workflow se inicia cuando se abre o actualiza una PR hacia `main`; también admite ejecución manual desde **Actions → NAGI Spanish voice preview → Run workflow** una vez que el workflow exista en la rama por defecto. El valor predeterminado sintetiza las dos primeras frases de la lección 1. Al terminar correctamente, descarga `nagi-spanish-preview-<run_id>` desde **Artifacts** de esa ejecución. El WAV no se incorpora automáticamente al sitio; primero escúchalo y decide si la voz te sirve.

Este flujo lee el MP3 desde `main` y el texto de la lección desde la rama de la PR. La ejecución manual permite elegir la cantidad de frases sin descargar el modelo en cada cambio de código.

## Si el modelo no está autorizado

El trabajo fallará con un mensaje de falta de `HF_TOKEN` si el secreto no existe. Si el acceso al modelo no está aprobado para la cuenta, o el token no tiene permiso de lectura, Hugging Face rechazará la descarga. Acepta primero las condiciones y revisa el token en la configuración del secreto; no lo incluyas en logs.

## Qué evaluar antes de integrar

Escucha pronunciación del español, claridad, artefactos, consistencia con la voz de referencia y tiempo de generación. El plan Render actual declara 512 MB de RAM, por lo que no se ejecuta el modelo en el servidor web. Si la muestra convence, el siguiente paso sería añadir el WAV como audio estático en una página de prueba y dejar el reproductor actual intacto hasta que lo apruebes.

## Alternativa local

También se puede ejecutar la misma prueba en un equipo local con Python 3.10+ y las dependencias de `tools/requirements-pocket-tts-preview.txt`:

```bash
python -m venv ../aula-pocket-preview-env
# Windows PowerShell: ..\\aula-pocket-preview-env\\Scripts\\Activate.ps1
# macOS/Linux: source ../aula-pocket-preview-env/bin/activate
python -m pip install --upgrade pip
# Linux:
python -m pip install --extra-index-url https://download.pytorch.org/whl/cpu -r tools/requirements-pocket-tts-preview.txt
# macOS/Windows:
python -m pip install -r tools/requirements-pocket-tts-preview.txt
python tools/pocket_tts_nagi_preview.py --voice-audio /ruta/Nagi.mp3
```

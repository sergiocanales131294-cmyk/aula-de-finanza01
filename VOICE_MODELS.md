# Voces neuronales Piper

El selector de la lección usa Piper TTS en el navegador y ofrece dos voces masculinas en español:

- **Ald** (`es_MX-ald-medium`): español de México; modelo publicado bajo Unlicense. [Ficha](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_MX/ald/medium/MODEL_CARD)
- **Davefx** (`es_ES-davefx-medium`): español de España; modelo publicado bajo CC0. [Ficha](https://huggingface.co/rhasspy/piper-voices/blob/v1.0.0/es/es_ES/davefx/medium/MODEL_CARD)

El JavaScript de `@mintplex-labs/piper-tts-web` y ONNX Runtime Web se compila dentro de `app/static/piper/` conforme a sus licencias MIT. Los archivos WASM del fonemizador y ONNX Runtime se descargan desde las ubicaciones CDN configuradas por Piper; los pesos de voz se descargan desde `diffusionstudio/piper-voices` en Hugging Face al usar cada voz por primera vez. Los modelos se guardan en el almacenamiento privado del navegador. La inferencia ocurre localmente: el texto de la lección no se envía a un servicio de texto a voz.

`npm run build:voice` recompila el bundle estático de Piper en `app/static/piper/`.

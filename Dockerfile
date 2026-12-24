# Dockerfile para Aula de Finanzas
# Compatible con Fly.io (volumen persistente en /data) y Render.
FROM python:3.12-slim

# Pillow necesita libjpeg y zlib para manipular imágenes
RUN apt-get update && apt-get install -y --no-install-recommends \
    libjpeg62-turbo \
    zlib1g \
    libfreetype6 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /srv

# Copia requirements primero (capa cacheable para builds rápidos)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia el código
COPY app app

# Crea el directorio del volumen persistente (Fly.io lo monta aquí)
RUN mkdir -p /data

# Variables por defecto (se sobrescriben con fly secrets / render envVars)
ENV PORT=8000 \
    DB_PATH=/data/aula.db \
    PYTHONUNBUFFERED=1

EXPOSE 8000

# proxy-headers: para que FastAPI respete el X-Forwarded-* de Fly.io
# proxy-headers + forwarded-allow-ips: confiar en X-Forwarded-* del proxy de
# la plataforma (Render/Fly) para obtener la IP real del cliente y el esquema
# https; la app solo es accesible a través de ese proxy.
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips='*'"]

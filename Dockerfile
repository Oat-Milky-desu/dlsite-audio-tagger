FROM python:3.11-slim

LABEL org.opencontainers.image.source="https://github.com/Oat-Milky-desu/dlsite-audio-tagger"
LABEL org.opencontainers.image.description="DLsite Audio Tagger - Auto-tag audio files with DLsite metadata"
LABEL org.opencontainers.image.licenses="MIT"
LABEL org.opencontainers.image.url="https://github.com/Oat-Milky-desu/dlsite-audio-tagger"

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    libffi-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY config/ ./config/

RUN mkdir -p /app/data/audio

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
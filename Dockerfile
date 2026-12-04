FROM python:3.12-slim

# Tkinter (menu), PulseAudio (son) et une police
RUN apt-get update \
    && apt-get install -y --no-install-recommends tk libpulse0 libglib2.0-0 fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY map/ map/
COPY sprites/ sprites/
COPY sound/level_1_sound.mp3 sound/mario_jump.mp3 sound/mario_death.mp3 sound/

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
USER 1000:1000
CMD ["python", "src/Main.py"]

FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    libreoffice \
    fonts-dejavu \
    fonts-liberation \
    fonts-crosextra-carlito \
    fonts-crosextra-caladea \
    fonts-comic-neue \
    fonts-noto-core \
    fonts-hosny-amiri \
    fonts-sil-scheherazade \
    fontconfig \
    && fc-cache -f -v \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN pip install --no-cache-dir python-telegram-bot pillow

COPY bot.py .

CMD ["python", "bot.py"]

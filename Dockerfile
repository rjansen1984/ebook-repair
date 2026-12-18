FROM python:3.12-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends calibre \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY repair.py .

CMD ["python", "-u", "repair.py"]

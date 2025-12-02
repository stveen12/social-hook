
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    unzip \
    && wget -q https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb \
    && apt-get install -y ./google-chrome-stable_current_amd64.deb \
    && rm google-chrome-stable_current_amd64.deb \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY requirement.txt .

RUN pip install --no-cache-dir -r requirement.txt

COPY github.py .
COPY instagram.py .
COPY xtwitter.py .
COPY handler.py .
COPY db_helper.py .

COPY credentials/ ./credentials/

RUN mkdir -p data

EXPOSE 5000 5001 5003 8000

CMD ["python", "handler.py"]

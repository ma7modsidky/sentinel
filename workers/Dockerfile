FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Celery should not be run as root
RUN adduser --disabled-password --gecos "" celeryuser
USER celeryuser

# Command is handled by docker-compose (different for each worker type)
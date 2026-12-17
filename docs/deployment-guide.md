# Deployment Guide

Use `docker compose up --build -d` from the repository root to launch MySQL 8.0, Redis 7, Django/Gunicorn backend, Celery worker, and Nginx-served React frontend.
Ensure `.env` sets `DJANGO_DEBUG=False`, a strong `DJANGO_SECRET_KEY`, and production `DB_PASSWORD`.

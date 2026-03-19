# Production Deployment Guide

## Core Settings
- Set DEBUG=False
- Configure ALLOWED_HOSTS
- Use environment variables for secrets and SMTP

## Required Environment Variables
- SECRET_KEY
- EMAIL_HOST
- EMAIL_PORT
- EMAIL_HOST_USER
- EMAIL_HOST_PASSWORD

## Static Files
Run:
```bash
python manage.py collectstatic --noinput
```

## Gunicorn
Run:
```bash
gunicorn voting_system.wsgi:application --bind 0.0.0.0:8000 --workers 3
```

## Nginx Basic Reverse Proxy
Proxy traffic to Gunicorn at 127.0.0.1:8000 and serve /static/ from staticfiles directory.

## Security Checklist
- HTTPS enabled
- SESSION_COOKIE_SECURE=True
- CSRF_COOKIE_SECURE=True
- SECURE_SSL_REDIRECT=True
- SECURE_HSTS_SECONDS configured
- CSRF_TRUSTED_ORIGINS set

## Recommended Platforms
- Render
- Railway
- VPS (Nginx + Gunicorn + systemd)

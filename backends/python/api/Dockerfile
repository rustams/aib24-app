# ---------- Base stage ----------
FROM python:3.11-slim AS base

WORKDIR /var/www/api

# Install system dependencies for database clients and migrations
RUN apt-get update && apt-get install -y \
    default-mysql-client \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

COPY api/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# ---------- Development stage ----------
FROM base AS dev
# Note: Code will be mounted as volume in dev mode
# No COPY here to avoid overwriting mounted volume
ENV DJANGO_ENV=development \
    PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["sh", "-c", "python manage.py makemigrations \
  && python manage.py migrate --noinput \
  && python manage.py shell -c \"from django.contrib.auth import get_user_model; U=get_user_model(); u='${DJANGO_SUPERUSER_USERNAME:-admin}'; e='${DJANGO_SUPERUSER_EMAIL:-admin@example.com}'; p='${DJANGO_SUPERUSER_PASSWORD:-admin}'; U.objects.filter(username=u).exists() or U.objects.create_superuser(username=u, email=e, password=p)\" \
  && python manage.py runserver 0.0.0.0:8000"]

# ---------- Production stage ----------
FROM base AS prod
COPY api/ .
ENV DJANGO_ENV=production \
    PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["sh", "-c", "python manage.py makemigrations \
  && python manage.py migrate --noinput \
  && python manage.py shell -c \"from django.contrib.auth import get_user_model; U=get_user_model(); u='${DJANGO_SUPERUSER_USERNAME:-admin}'; e='${DJANGO_SUPERUSER_EMAIL:-admin@example.com}'; p='${DJANGO_SUPERUSER_PASSWORD:-admin}'; U.objects.filter(username=u).exists() or U.objects.create_superuser(username=u, email=e, password=p)\" \
  && gunicorn wsgi:application --bind 0.0.0.0:8000"]

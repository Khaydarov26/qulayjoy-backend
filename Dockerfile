# Dockerfile at repo root
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y binutils libproj-dev gdal-bin libgdal-dev gcc gettext && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 1) Copy requirements first for better caching
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# 2) Copy the code (NOTE: no leading slash here)
COPY backend/ /app/

ENV DJANGO_SETTINGS_MODULE=renthub.settings
RUN python manage.py collectstatic --noinput || true

CMD ["gunicorn", "renthub.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]

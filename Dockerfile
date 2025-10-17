# Dockerfile optimizado para Django con Poetry
FROM python:3.11.0-slim

# Variables de entorno para Python y Poetry
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VERSION=2.0.1 \
    POETRY_HOME="/opt/poetry" \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_CACHE_DIR=/tmp/poetry_cache

# Agregar Poetry al PATH
ENV PATH="$POETRY_HOME/bin:$PATH"

# Establecer directorio de trabajo
WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Instalar Poetry
RUN curl -sSL https://install.python-poetry.org | python3 - && \
    chmod +x /opt/poetry/bin/poetry

# Copiar archivos de dependencias
COPY pyproject.toml poetry.lock* ./

# Instalar dependencias de Python usando Poetry
# --no-root: No instala el proyecto como paquete (solo las dependencias)
# --only main: Solo instala dependencias principales (no dev)
RUN poetry install --no-root --only main && \
    rm -rf $POETRY_CACHE_DIR

# Copiar el código de la aplicación
COPY . .

# Crear directorio para archivos estáticos
RUN mkdir -p /app/staticfiles

# Exponer el puerto de Django
EXPOSE 8000

# Comando por defecto (puede ser sobreescrito por docker-compose)
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

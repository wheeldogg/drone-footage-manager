# Dockerfile for Drone Parser Django
# Multi-stage build for smaller production images

# =============================================================================
# Base Stage
# =============================================================================
FROM python:3.12-slim as base

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    # For PostgreSQL
    libpq-dev \
    # For Pillow
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    # For general build
    gcc \
    && rm -rf /var/lib/apt/lists/*

# =============================================================================
# Development Stage
# =============================================================================
FROM base as development

# Install development dependencies
RUN pip install --upgrade pip

# Copy requirements and install
COPY pyproject.toml ./
RUN pip install -e ".[dev]"

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Default command for development
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

# =============================================================================
# Production Stage
# =============================================================================
FROM base as production

# Install production dependencies only
RUN pip install --upgrade pip

COPY pyproject.toml ./
RUN pip install -e .

# Copy application code
COPY . .

# Collect static files
RUN python manage.py collectstatic --no-input

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health/ || exit 1

# Production command using gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "3", "--threads", "2", "config.wsgi:application"]

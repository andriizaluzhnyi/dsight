FROM python:3.13.14-slim

# Allow overriding the client at build time: docker build --build-arg CLIENT=OtherClient
ARG CLIENT=Danone

ARG CLIENT

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    CLIENT=${CLIENT}

# Set working directory
WORKDIR /app

# Install system dependencies and Python packages
COPY pyproject.toml ./
RUN apt-get update \
    && apt-get install -y --no-install-recommends htop \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir . \
    && pip install --no-cache-dir gunicorn==23.0.0

# Copy application code
COPY . ./

# Expose port
EXPOSE 5000

# Run gunicorn with optimized configuration
# Use config file for better performance tuning
ENTRYPOINT ["sh", "infra/entrypoint.sh"]

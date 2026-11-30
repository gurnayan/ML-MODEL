# SocialShield AI Backend Container
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# Install system dependencies: Tesseract OCR and OpenCV runtime libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-eng \
    libgl1 \
    libglib2.0-0 \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python requirements
COPY SocialShield/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code and runtime assets
COPY SocialShield/backend/ ./backend/
COPY SocialShield/cv/ ./cv/
COPY SocialShield/ml/ ./ml/
COPY SocialShield/demo_samples/ ./demo_samples/
COPY SocialShield/uploads/ ./uploads/
COPY SocialShield/socialshield.db .

# Ensure runtime directories exist
RUN mkdir -p /app/uploads /app/demo_samples

# Expose default port
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD sh -c "curl -fsS http://localhost:${PORT:-8000}/health || exit 1"

# Start FastAPI backend
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]

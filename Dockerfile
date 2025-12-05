FROM python:3.7-slim

WORKDIR /app

# Install system dependencies (gcc needed for backports.zoneinfo)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libc-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements-web.txt .
RUN pip install --no-cache-dir -r requirements-web.txt

# Copy application code
COPY . .

# Environment variables
ENV FLASK_ENV=development
ENV MOCK_AUDIO=true
ENV HOST=0.0.0.0
ENV PORT=5000

EXPOSE 5000

CMD ["python", "run.py"]

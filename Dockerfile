# ========================================================
# SAMRAT JARVIS - Production Docker Container
# Multi-stage build for FastAPI backend + React Vite Frontend
# ========================================================

# Stage 1: Build React Frontend
FROM node:20-alpine AS frontend-builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# Stage 2: Python Backend Runtime
FROM python:3.10-slim AS runner
WORKDIR /app

# Install system dependencies (audio, cv2, tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    portaudio19-dev \
    libasound2-dev \
    libgl1-mesa-glx \
    libglib2.0-0 \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy Backend and Build Artifacts
COPY backend/ ./backend/
COPY --from=frontend-builder /app/dist ./dist

# Environment settings
ENV HOST=0.0.0.0
ENV PORT=8000
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

# Start server
CMD ["python", "backend/server.py"]

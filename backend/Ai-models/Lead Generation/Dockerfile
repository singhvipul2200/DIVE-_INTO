
# ============================================================
# Stage 1: Build Python dependency wheels
# Keeps dependency preparation separate from the runtime image.
# ============================================================
FROM python:3.11-slim AS builder

WORKDIR /build

# Copy requirements first so Docker can cache dependency builds.
COPY requirements.txt .

# Build wheels for the project's Python dependencies.
RUN python -m pip install --upgrade pip \
    && python -m pip wheel --no-cache-dir --wheel-dir=/wheels -r requirements.txt


# ============================================================
# Stage 2: Production runtime
# Contains the application and installed dependencies only.
# ============================================================
FROM python:3.11-slim AS runtime

# Python container best practices:
# - Avoid generating .pyc files
# - Send logs directly to Docker logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8001

WORKDIR /app

# Install dependencies from the wheels built in stage 1.
COPY --from=builder /wheels /wheels
COPY --from=builder /build/requirements.txt ./requirements.txt

RUN python -m pip install --no-cache-dir --no-index \
        --find-links=/wheels -r requirements.txt \
    && rm -rf /wheels

# Copy the verified application entry point and configuration.
COPY api.py config.py ./

# Copy the application modules used by api.py.
COPY routers ./routers
COPY src ./src

# Run the API as a non-root user for better container security.
RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app

USER appuser

# The FastAPI application listens on port 8001 by default.
EXPOSE 8001

# Verify that FastAPI's actual /health endpoint responds successfully.
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request,os; urllib.request.urlopen('http://127.0.0.1:'+os.getenv('PORT','8001')+'/health',timeout=3)" || exit 1

# Bind to all interfaces inside the container.
CMD ["sh", "-c", "uvicorn api:app --host 0.0.0.0 --port ${PORT:-8001}"]

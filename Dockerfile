FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv
# Venv lives outside /app so the bind mount (.:/app) does not hide it behind the host's .venv.
ENV UV_PROJECT_ENVIRONMENT=/opt/venv PATH="/opt/venv/bin:$PATH"
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project
COPY . .
EXPOSE 8000 5678
# debugpy wraps uvicorn; add --wait-for-client after the port to pause startup until VS Code attaches.
CMD ["python", "-m", "debugpy", "--listen", "0.0.0.0:5678", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
# CMD ["python", "-m", "debugpy", "--listen", "0.0.0.0:5678", "--wait-for-client", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

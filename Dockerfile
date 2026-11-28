
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install uv
COPY --from=ghcr.io/astral-sh/uv:0.8.15 /uv /uvx /bin/

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev --no-install-project

# Copy backend source code
COPY api ./api
COPY app ./app
COPY config ./config
COPY database ./database
COPY helper ./helper
COPY services ./services
COPY utils ./utils
COPY model_training ./model_training

# Copy model weights
COPY best_model.pth ./best_model.pth

RUN mkdir -p logs

EXPOSE 8000

CMD ["uv", "run", "--no-sync", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

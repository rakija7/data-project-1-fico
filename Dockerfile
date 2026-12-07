FROM python:3.12-slim
LABEL org.opencontainers.image.source="https://github.com/rakija7/data-project-1-fico"
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen
COPY . .
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH=/app/src
CMD ["python", "src/pipeline.py"]


# Use Python 3.14 with uv preinstalled
FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim

# Set working directory inside the image
WORKDIR /app

# Copy dependency files first
COPY pyproject.toml uv.lock ./

# Install project dependencies
RUN uv sync --frozen --no-dev --no-install-project

# Copy application source code
COPY main.py storage.py ./

# Document the application port
EXPOSE 8000

# Start FastAPI using Uvicorn
CMD ["uv", "run", "--no-sync", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

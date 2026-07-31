# Lightweight python environment
FROM python:3.10-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory inside the container
WORKDIR /app

# Copy package configuration and backend code
COPY pyproject.toml /app/
COPY backend /app/backend

# Install dependencies from pyproject.toml
RUN pip install --no-cache-dir .

EXPOSE 8000

# Run the application
CMD ["python", "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
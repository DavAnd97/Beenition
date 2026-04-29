# Use the official Python 3.12 slim image
FROM python:3.12-slim

# Set the working directory
WORKDIR /app

# Install Poetry and other necessary dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    curl \
    build-essential \
    libvips-dev \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Add Poetry to PATH
ENV PATH="/root/.local/bin:$PATH"

# Copy the pyproject.toml and poetry.lock files
COPY pyproject.toml poetry.lock ./


RUN poetry config virtualenvs.create false

# Install dependencies using Poetry
RUN poetry install --no-root

# Playwright dependencies
RUN poetry run python -m playwright install --with-deps chromium
# Copy the rest of the application files
COPY . .


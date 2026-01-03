FROM python:3.10-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers and dependencies
# We need to install the system dependencies for playwright
RUN pip install playwright && playwright install --with-deps chromium

COPY . .

# ENTRYPOINT is handled by docker-compose command

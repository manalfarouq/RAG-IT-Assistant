FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Folders the API writes to: the index, and the downloaded embedding model
RUN useradd --create-home api && mkdir -p chroma /home/api/.cache && chown api chroma /home/api/.cache
USER api

EXPOSE 8000
HEALTHCHECK --start-period=180s CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://localhost:8000/health', timeout=3)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

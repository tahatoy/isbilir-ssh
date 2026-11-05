# Python AI servisi (FastAPI). Bağlam: repo kökü.  docker build -f deploy/ai.Dockerfile -t isbilir-ai .
FROM python:3.11-slim
# pyodbc için Microsoft ODBC Driver 18
RUN apt-get update && apt-get install -y --no-install-recommends curl gnupg ca-certificates unixodbc \
 && curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft.gpg \
 && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/microsoft.gpg] https://packages.microsoft.com/debian/12/prod bookworm main" > /etc/apt/sources.list.d/mssql.list \
 && apt-get update && ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18 \
 && apt-get purge -y gnupg && rm -rf /var/lib/apt/lists/*
WORKDIR /app/src/ai-service
COPY src/ai-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ai-service/ .
# Kılavuz ve bültenler (RAG kaynakları), servis değerlendirme verileri
COPY data/docs /app/data/docs
RUN useradd -m app && chown -R app /app
USER app
ENV PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8
EXPOSE 8765
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8765/health')" || exit 1
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8765", "--workers", "2"]

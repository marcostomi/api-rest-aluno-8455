FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py resumo_8455.json ./
RUN useradd --create-home --uid 1001 appuser
USER appuser
EXPOSE 8080
CMD exec gunicorn --bind 0.0.0.0:${PORT} app:app

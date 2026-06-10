FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_RUN_HOST=0.0.0.0 \
    FLASK_RUN_PORT=5000

WORKDIR /app

RUN adduser --disabled-password --gecos "" appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY todo_project ./todo_project

RUN mkdir -p /app/todo_project/instance && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 5000

WORKDIR /app/todo_project
CMD ["python", "run.py"]

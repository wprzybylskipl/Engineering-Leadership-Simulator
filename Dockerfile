FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN addgroup --system app && adduser --system --ingroup app app

COPY pyproject.toml README.md /app/
COPY src /app/src

RUN mkdir -p /app/data && chown -R app:app /app

RUN pip install --upgrade pip && pip install .

USER app

EXPOSE 8000

CMD ["uvicorn", "engineering_leadership_simulator.main:app", "--host", "0.0.0.0", "--port", "8000"]

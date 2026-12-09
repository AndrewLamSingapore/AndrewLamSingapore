FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app
COPY requirements.pip-security.txt requirements.txt ./
RUN python -m pip install --no-cache-dir --no-deps --require-hashes --index-url https://pypi.org/simple -r requirements.pip-security.txt && python -m pip install --no-cache-dir --only-binary=:all: -r requirements.txt 'psycopg[binary]==3.3.9'
COPY app ./app
COPY config ./config
COPY scripts/public_execution_lab.py ./scripts/public_execution_lab.py
COPY qualification-probe.py ./qualification-probe.py
ARG BASE_REVISION
ARG PATCH_SHA256
LABEL org.opencontainers.image.revision=$BASE_REVISION org.orqevia.qualification.patch-sha256=$PATCH_SHA256
USER 10001:10001
ENTRYPOINT ["python","/app/qualification-probe.py"]

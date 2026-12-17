FROM python:3.12

WORKDIR /app

RUN pip install --no-cache-dir pdm

RUN python -m venv /app/.venv
ENV VIRTUAL_ENV=/app/.venv
ENV PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml pdm.lock README.md ./

COPY src ./src

RUN pdm install --prod

ENTRYPOINT ["python", "-m", "user_backend"]

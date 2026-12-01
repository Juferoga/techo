FROM python:3.12.16-slim-bookworm AS base
WORKDIR /workspace
ENV PYTHONDONTWRITEBYTECODE=1
COPY . .

FROM base AS test
USER nobody
RUN python -m unittest discover --start-directory tests --top-level-directory . --verbose

# TaskFlow API

FastAPI + SQLAlchemy + PostgreSQL task manager, built as a GitHub Actions practice project.

## Run locally
    make install
    make test
    make run          # http://localhost:8000/docs

## Run with Docker
    docker compose up --build

## Workflows
- `ci.yml`: ruff lint/format, tests (Python 3.11/3.12/3.13 matrix + Postgres service, coverage), bandit + pip-audit
- `docker.yml`: build, Trivy scan, push to GHCR
- `codeql.yml`: CodeQL analysis
- `release.yml`: GitHub release on `v*.*.*` tag
- `dependabot.yml`: weekly updates (pip, actions, docker)

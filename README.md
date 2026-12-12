# TaskFlow API

A FastAPI + PostgreSQL task manager, built as a hands-on project to design and operate a **complete CI/CD pipeline with GitHub Actions**, from hosted runners to a self-hosted runner on AWS EC2.

[![CI](https://github.com/Mabrouka-Messaoudi/taskflow-api/actions/workflows/ci.yml/badge.svg)](https://github.com/Mabrouka-Messaoudi/taskflow-api/actions/workflows/ci.yml)
[![Docker](https://github.com/Mabrouka-Messaoudi/taskflow-api/actions/workflows/docker.yml/badge.svg)](https://github.com/Mabrouka-Messaoudi/taskflow-api/actions/workflows/docker.yml)
[![CodeQL](https://github.com/Mabrouka-Messaoudi/taskflow-api/actions/workflows/codeql.yml/badge.svg)](https://github.com/Mabrouka-Messaoudi/taskflow-api/actions/workflows/codeql.yml)
[![Self-hosted CI](https://github.com/Mabrouka-Messaoudi/taskflow-api/actions/workflows/self-hosted.yml/badge.svg)](https://github.com/Mabrouka-Messaoudi/taskflow-api/actions/workflows/self-hosted.yml)

## Why this project

The API is intentionally simple: it is the excuse. The goal is everything around it. Every push has to be linted, tested on several Python versions against a real PostgreSQL database, scanned for vulnerabilities, packaged as a Docker image and published, without anyone running a command by hand. The same pipeline also runs on a runner I installed and secured myself on EC2, which is where most of the real-world decisions (and mistakes) happened.

## Architecture

![Architecture of the CI/CD pipeline](docs/architecture.gif)

1. **Push or pull request.** A developer pushes to the repository. Dependabot also opens weekly PRs for outdated dependencies, actions and base images.
2. **Workflows are triggered.** GitHub Actions starts the relevant workflows: CI, Docker, CodeQL, Release, and a dedicated self-hosted workflow.
3. **Jobs are dispatched to runners.** Pull requests and most jobs run on **GitHub-hosted runners** (a fresh VM per job). A separate workflow runs on my **self-hosted runner on EC2**, only for pushes to `main` and manual runs.
4. **Quality and security gates.** Lint, tests with coverage, static analysis, dependency audit and image scan must all pass. On success, the image is published to GHCR. On failure, the author is notified by email and fixes the problem.

## What each workflow does

| Workflow | Trigger | Purpose |
|---|---|---|
| `ci.yml` | push, PR | ruff lint and format, tests on Python 3.11 / 3.12 / 3.13 with a PostgreSQL service container and a coverage threshold of 85%, then bandit and pip-audit |
| `docker.yml` | push, PR, tags | Multi-stage build, Trivy scan of the image (results sent to the Security tab), push to GHCR on `main` and tags only |
| `codeql.yml` | push, PR, weekly | GitHub's static analysis for Python |
| `release.yml` | tag `v*.*.*` | Creates a GitHub release with generated notes |
| `self-hosted.yml` | push to `main`, manual | Runs lint and tests on the EC2 runner |
| Dependabot | weekly | Grouped update PRs for pip, GitHub Actions and Docker |

## Self-hosted runner on EC2

- **Network:** no inbound rules are needed. The runner opens an outbound HTTPS connection (443) to GitHub and waits for jobs. Only SSH, restricted to my IP, is open inbound.
- **Isolation:** it runs as a dedicated `runner` user without sudo, installed as a systemd service, on Ubuntu 24.04.
- **Public repository, so strict triggers:** self-hosted jobs run only on `push` to `main` and `workflow_dispatch`, never on `pull_request`, and workflows from outside collaborators require approval. Otherwise a PR from a fork could execute code on my machine.
- **Known trade-offs:** the runner is persistent (the workspace survives between jobs) and its user belongs to the `docker` group, which is root-equivalent on that host. An ephemeral runner would remove the first risk.

## Real incidents, and what they taught me

- **Vulnerable dependency caught by the pipeline.** The `security` job failed because `pip-audit` found 7 known vulnerabilities in `starlette`, a transitive dependency pinned indirectly by my FastAPI version. I reproduced it locally, upgraded FastAPI, and re-ran the audit before pushing.
- **Compromised GitHub Action.** The `docker` workflow failed because the `trivy-action` tag I referenced no longer existed: tags of that action were hijacked in a [supply-chain attack in March 2026](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) and then removed. The job failed at action resolution, so nothing malicious ran. I moved to a safe release. Lesson: third-party actions are code running with your permissions, so versions must be pinned and reviewed.
- **Dependabot noise.** The first push triggered 11 separate PRs. I switched to grouped updates to keep the review load manageable.

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate        # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements-dev.txt

ruff check . && ruff format --check .
pytest --cov
uvicorn app.main:app --reload     # http://localhost:8000/docs
```

With Docker:

```bash
docker compose up --build
```

## API

| Method | Route | Description |
|---|---|---|
| GET | `/health` | Health check and version |
| GET | `/tasks?done=true` | List tasks, optionally filtered |
| POST | `/tasks` | Create a task |
| GET / PATCH / DELETE | `/tasks/{id}` | Read, update or delete a task |

## Project structure

```text
.
├── app/                    # FastAPI application (routers, models, schemas, crud)
├── tests/                  # pytest suite
├── docs/architecture.gif   # animated pipeline diagram (architecture.png = still)
├── .github/
│   ├── workflows/          # ci, docker, codeql, release, self-hosted
│   └── dependabot.yml
├── Dockerfile              # multi-stage, non-root user, healthcheck
└── docker-compose.yml      # API + PostgreSQL
```

## Tech stack

Python, FastAPI, SQLAlchemy, PostgreSQL, pytest, ruff, bandit, pip-audit, Docker, Trivy, CodeQL, GitHub Actions, GHCR, Dependabot, AWS EC2.

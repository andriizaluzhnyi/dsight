# DSights

Advanced analytics and insights platform with AI-powered data analysis, built on FastAPI.

This guide walks through setting up the project from a clean machine: installing Python, creating a virtual environment, installing dependencies, starting PostgreSQL/Redis, and running the API.

## Prerequisites

- **Python 3.13+** (the project pins `requires-python = ">=3.13"` in `pyproject.toml`)
- **Docker** and **Docker Compose** (for PostgreSQL and Redis)
- **Git**

## 1. Install Python 3.13

Check whether a suitable version is already installed:

```bash
python --version
```

If it reports anything below `3.13`, install Python 3.13:

- **Windows**: download the installer from [python.org/downloads](https://www.python.org/downloads/) and make sure "Add python.exe to PATH" is checked during setup.
- **macOS**: `brew install python@3.13`
- **Linux (Debian/Ubuntu)**: `sudo apt install python3.13 python3.13-venv`

> These package managers install the latest available patch on the `3.13` line, which may not exactly match `3.13.14`. The recommended patch version is `3.13.14`; after installing, run `python --version` to confirm. If you need that exact patch, use pyenv below.

If you manage multiple Python versions, [pyenv](https://github.com/pyenv/pyenv) / [pyenv-win](https://github.com/pyenv-win/pyenv-win) is a convenient way to install and switch between them:

```bash
pyenv install 3.13.14
pyenv local 3.13.14
```

## 2. Clone the repository

```bash
git clone <repository-url> dsights
cd dsights
```

## 3. Install dependencies

This project uses [uv](https://docs.astral.sh/uv/) for dependency management (see `uv.lock`). Install uv if you don't already have it:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Create the virtual environment:

```bash
python -m venv .venv
```

Activate it so the plain commands used later in this guide (`pytest`, `flake8`, `mypy`, `python app.py`, ...) resolve to the installed tools:

```bash
# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# Windows (cmd)
.venv\Scripts\activate.bat

# macOS / Linux
source .venv/bin/activate
```

Then sync the project — this installs dependencies from `uv.lock` into the active `.venv`, including the `test`, `lint`, and `typing` extras:

```bash
uv sync --all-extras
```

> **If you use pip** instead of uv: install the project with extras directly:
>
> ```bash
> python -m pip install --upgrade pip
> pip install -e ".[test,lint,typing]"
> ```

All commands below assume the virtual environment is active. If a terminal reports `ModuleNotFoundError` for a package that's clearly installed, double-check the interpreter in use — it is usually a sign the global Python is being used instead of `.venv`.

## 4. Configure environment variables

Copy the example env file and adjust values as needed:

```bash
cp .env.example .env
```

| Variable            | Description                                                 | Default                                                  |
|---------------------|-------------------------------------------------------------|----------------------------------------------------------|
| `APP_ENV`           | Application environment (`development`, `testing`, ...)     | `development`                                            |
| `API_TOKEN`         | API authentication token                                    | *(none — must be set)*                                   |
| `CLIENT`            | Client name shown in the API title                          | *(none — must be set)*                                   |
| `POSTGRES_HOST`     | PostgreSQL host                                             | `localhost`                                              |
| `POSTGRES_PORT`     | PostgreSQL port (matches the host port in the compose file) | `5433`                                                   |
| `POSTGRES_USER`     | PostgreSQL user                                             | `postgres`                                               |
| `POSTGRES_PASSWORD` | PostgreSQL password                                         | `password`                                               |
| `POSTGRES_DB`       | PostgreSQL database name                                    | `postgres`                                               |
| `DATABASE_URL`      | Full PostgreSQL connection string                           | `postgresql://postgres:password@localhost:5433/postgres` |
| `REDIS_HOST`        | Redis host                                                  | `localhost`                                              |
| `REDIS_PORT`        | Redis port                                                  | `6379`                                                   |
| `REDIS_URL`         | Full Redis connection string                                | `redis://localhost:6379/0`                               |

## 5. Start PostgreSQL and Redis

`dev.docker-compose.yaml` provisions a local PostgreSQL and Redis instance for development:

```bash
docker compose -f dev.docker-compose.yaml up -d
```

This starts:

- **PostgreSQL 18** on `localhost:5433` (user: `postgres`, password: `password`, db: `postgres`)
- **Redis 8** on `localhost:6379`

> These are just defaults. `docker compose` automatically reads a `.env` file in the same directory, so the values you set in step 4 (`POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `POSTGRES_PORT`, `REDIS_PORT`) override them — run this command from the project root, where your `.env` lives.

Verify both containers are healthy:

```bash
docker compose -f dev.docker-compose.yaml ps
```

Stop them when you're done:

```bash
docker compose -f dev.docker-compose.yaml down
```

### PostgreSQL 18+ volume mount

`postgres:18` changed where it expects its data volume mounted. Starting with 18, the image wants a single mount at `/var/lib/postgresql` (data then lives in a subdirectory like `18/docker`), not the old `/var/lib/postgresql/data` path used by earlier versions — see [docker-library/postgres#1259](https://github.com/docker-library/postgres/pull/1259). `dev.docker-compose.yaml` already mounts at the correct `/var/lib/postgresql`:

```yaml
volumes:
  - postgres_data:/var/lib/postgresql
```

If the `postgres` container keeps restarting with an error like:

```text
Error: in 18+, these Docker images are configured to store database data in a
       format which is compatible with "pg_ctlcluster" ...
       there appears to be PostgreSQL data in:
         /var/lib/postgresql/data (unused mount/volume)
```

it means something is still mounted at the old `/var/lib/postgresql/data` path — merely having a mount there (even an empty one) triggers this error, regardless of how many times you delete the volume. Deleting the wrong volume won't fix it either: Docker Compose names volumes `<project>_<volume>` (e.g. `dsights-engine_postgres_data`), not just `postgres_data`, so confirm the exact name with `docker volume ls` before removing anything. To reset cleanly once the compose file is correct:

```bash
docker compose -f dev.docker-compose.yaml down -v
docker compose -f dev.docker-compose.yaml up -d
```

## 6. Run the application

With the virtual environment active and containers running:

```bash
python app.py
```

This starts Uvicorn with hot reload on `http://0.0.0.0:5000` (configurable via `UVICORN_HOST`, `UVICORN_PORT`, `UVICORN_LOG_LEVEL` env vars).

Equivalently, you can run Uvicorn directly:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
```

Once running, open:

- Swagger UI: <http://localhost:5000/docs>
- ReDoc: <http://localhost:5000/redoc>
- OpenAPI schema: <http://localhost:5000/openapi.json>

## Running tests

```bash
pytest
```

## Linting and type checking

```bash
flake8 --config=.flake8 .
mypy --config-file=pyproject.toml .
```

## Docker (production image)

A `Dockerfile` is provided for building a production image (served with Gunicorn + Uvicorn workers):

```bash
docker build --build-arg CLIENT=Danone -t dsights-engine .
```

The image copies the whole project (`COPY . ./`) and serves it via `infra/entrypoint.sh`, which runs `gunicorn -c infra/gunicorn.conf.py app.main:app`. Both build and container startup have been verified to work end-to-end.

Run it:

```bash
docker run --rm -p 5000:5000 -e API_TOKEN=your_token dsights-engine
```

> **Note:** the `alembic -c migrations/alembic.ini upgrade head` line in `infra/entrypoint.sh` is currently commented out — `migrations/alembic.ini` doesn't exist yet in this repository, and `alembic` isn't a declared dependency. Uncomment it once real migrations are added.

## Project structure

```text
├── app/                     # FastAPI-specific layer (routing, middlewares)
├── models/                  # Pure mathematical models & core algorithms
├── schemas/                 # Pydantic serialization/deserialization contracts
├── storage/                 # ◄ THE UNIFIED DATA ACCESS LAYER ◄
│   ├── __init__.py          # Exposes the main managers (keeps subfolders empty)
│   ├── base.py              # The StorageManager singleton & locks
│   ├── database.py          # DataBaseManager (SQL executions, queries)
│   ├── aggregation.py       # AggregationManager (Polars aggregations, file reading)
│   └── orchestrator.py      # Orchestrator (coordinates DB, aggregation, & Redis)
├── constants/               # Pure data folder (7-9 baked Parquet tables)
├── infra/                   # Docker/infrastructure configs
│   ├── entrypoint.sh        # Container entrypoint (runs gunicorn)
│   └── gunicorn.conf.py     # Gunicorn production config
├── .flake8                  # Flake8 config
├── Dockerfile
└── dev.docker-compose.yaml
```

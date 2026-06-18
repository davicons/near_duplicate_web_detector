# Configuration

The project reads runtime configuration from environment variables through `python-decouple`.

Use `.env.example` as the local template. Do not commit real `.env` files or secrets.

## Modules

Configuration is separated into small modules:

- `config/settings.py`: Django settings entry point.
- `config/env.py`: environment variable helpers and `BASE_DIR`.
- `config/database.py`: database configuration.
- `config/api.py`: Django REST Framework and drf-spectacular configuration.

## Variables

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key. |
| `DJANGO_DEBUG` | Enables or disables debug mode. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated allowed hosts. |
| `POSTGRES_DB` | PostgreSQL database name. |
| `POSTGRES_USER` | PostgreSQL user. |
| `POSTGRES_PASSWORD` | PostgreSQL password. |
| `POSTGRES_HOST` | PostgreSQL host. |
| `POSTGRES_PORT` | PostgreSQL port. |
| `CAPTURE_TIMEOUT_MS` | Playwright capture timeout in milliseconds. |
| `BASELINE_CLONE_THRESHOLD` | Provisional structural baseline clone threshold. |
| `BASELINE_NEAR_DUPLICATE_THRESHOLD` | Provisional structural baseline near-duplicate threshold. |
| `VOLATILE_DOM_ATTRIBUTES` | Comma-separated DOM attributes removed during normalization. |

## Boundary

The baseline thresholds are implementation configuration for the provisional baseline. They are not paper parameters and must be calibrated with a labelled dataset before research claims are made.

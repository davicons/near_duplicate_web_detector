# Near Duplicate Web Detector

Academic prototype based on the paper **"Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference"** by Corazza, Di Martino, Peron, and Starace.

This first iteration implements a Django REST Framework API and a structural baseline for DOM similarity. It does **not** implement real Tree Kernels, and Tree Kernels must not be implemented in the current phase.

## Project Objective

Develop a Django REST Framework API that captures the DOM of web pages, normalizes it, represents it as a tree, compares two web states, and classifies them as `clone`, `near_duplicate`, or `distinct`.

The final academic objective is to implement a Tree Kernel-based method for detecting redundant web states during automated model inference, with the purpose of reducing unnecessary automated E2E tests. The current structural baseline is temporary and exists only to validate the API, persistence model, normalization pipeline, and quality strategy before implementing real Tree Kernels.

Current phase rule: do not implement Tree Kernels yet.
Current implementation rule: implement only the initial structural baseline.

## Scope

- Capture web states from public HTTP/HTTPS URLs with Playwright.
- Normalize HTML while preserving DOM parent-child structure.
- Compare stored or captured states using a configurable structural baseline.
- Classify results as `clone`, `near_duplicate`, or `distinct`.
- Persist captured states and comparisons.

## API

- `POST /api/v1/states/capture/`
- `POST /api/v1/states/compare/`
- `POST /api/v1/urls/compare/`
- `GET /api/v1/states/`
- `GET /api/v1/comparisons/`
- `GET /api/schema/`
- `GET /api/docs/`

## Setup

```powershell
pip install -r requirements.txt
python -m playwright install chromium
python manage.py migrate
python -m pytest
python manage.py runserver
```

The mandatory runtime stack is Python, Django, Django REST Framework, PostgreSQL, Playwright, BeautifulSoup, lxml, pytest, pytest-django, and drf-spectacular for OpenAPI. PostgreSQL is the default database for runtime configuration; tests use SQLite to keep the local verification suite isolated from an external database service.

Runtime configuration is read from environment variables. Use `.env.example` as the template for local `.env` values, and do not commit real secrets.

Docker and Docker Compose are planned for a later infrastructure phase. They are intentionally not included in this iteration.

The required initial academic workflow is documented in `docs/initial-workflow.md`.

The separation between original paper method, project adaptation, provisional baseline, proposed improvement, and future work is documented in `docs/methodology-traceability.md`.

Scientific documentation for this iteration is maintained in `docs/scientific-documentation.md`.

## Baseline

The implemented baseline combines:

- tag frequency similarity;
- node-count similarity;
- maximum-depth similarity;
- parent-child relation similarity;
- tag-sequence similarity.

Default provisional thresholds:

- `similarity >= 0.95`: `clone`
- `similarity >= 0.75 and < 0.95`: `near_duplicate`
- `similarity < 0.75`: `distinct`

These thresholds must be calibrated with a labelled dataset.

## Later Infrastructure Phase

- Add a Dockerfile for the Django API.
- Add Docker Compose services for the API and PostgreSQL.
- Include Playwright browser installation in the container image.
- Document containerized test and migration commands.

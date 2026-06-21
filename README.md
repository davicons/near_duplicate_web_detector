# Near Duplicate Web Detector

Academic prototype based on the paper **"Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference"** by Corazza, Di Martino, Peron, and Starace.

This iteration implements a Django REST Framework API for capturing, normalizing, comparing, and classifying web states. The current codebase includes both the original structural baseline and Tree Kernel similarity services.

## Project Objective

Develop a Django REST Framework API that captures the DOM of web pages, normalizes it, represents it as a tree, compares two web states, and classifies them as `clone`, `near_duplicate`, or `distinct`.

The academic objective is to implement a Tree Kernel-based method for detecting redundant web states during automated model inference, with the purpose of reducing unnecessary automated E2E tests.

Current implementation status: Tree Kernel services are present in code and are exposed through the comparison API. The structural baseline remains available as `structural_baseline_v1`.

## Scope

- Capture web states from public HTTP/HTTPS URLs with Playwright.
- Normalize HTML while preserving DOM parent-child structure.
- Compare stored or captured states using either the structural baseline or the implemented Tree Kernel services.
- Classify results as `clone`, `near_duplicate`, or `distinct`.
- Persist captured states and comparisons.

## API

- `POST /api/v1/states/capture/`
- `POST /api/v1/states/compare/`
- `POST /api/v1/urls/compare/`
- `GET /api/v1/states/`
- `GET /api/v1/comparisons/`
- `GET /` redirects to `/api/docs/`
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

The structural baseline is available as `structural_baseline_v1`. It combines:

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

## Tree Kernel Implementation

The current implementation exposes the following algorithms:

- `tree_kernel_combined_v1`: combined Tree Kernel score using STK, SSTK, and PTK components.
- `tree_kernel_stk_v1`: Subtree Kernel.
- `tree_kernel_sstk_v1`: Subset Tree Kernel.
- `tree_kernel_ptk_v1`: Partial Tree Kernel.

The API currently defaults to `tree_kernel_combined_v1` when no algorithm is supplied.

Important methodology note: the paper describes Tree Kernel similarity vectors used as input features for an SVM classifier. The current project classifies direct similarity scores with configurable thresholds. That threshold-based classification is an engineering implementation decision, not a reported experimental procedure from the paper.

## Later Infrastructure Phase

- Add a Dockerfile for the Django API.
- Add Docker Compose services for the API and PostgreSQL.
- Include Playwright browser installation in the container image.
- Document containerized test and migration commands.
- Calibrate thresholds with a labelled dataset.
- Add an evidence-backed SVM classification workflow if the project aims to reproduce the paper more closely.

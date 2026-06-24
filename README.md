# Near Duplicate Web Detector

Academic prototype based on the paper **"Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference"** by Corazza, Di Martino, Peron, and Starace.

This iteration implements a Django REST Framework API for capturing, normalizing, comparing, and classifying web states. The current comparison API defaults to the provisional structural baseline, and the detector API exposes the phase 2 Tree Kernel similarity-vector generator.

## Project Objective

Develop a Django REST Framework API that captures the DOM of web pages, normalizes it, represents it as a tree, compares two web states, and classifies them as `clone`, `near_duplicate`, or `distinct`.

The academic objective is to implement a Tree Kernel-based method for detecting redundant web states during automated model inference, with the purpose of reducing unnecessary automated E2E tests.

Current implementation status: the active default comparison method is the structural baseline available as `structural_baseline_v1`. The phase 2 vector generator is available as `tree_kernel_vector:v2` and does not train an SVM yet.

## Scope

- Capture web states from public HTTP/HTTPS URLs with Playwright.
- Normalize HTML while preserving DOM parent-child structure.
- Compare stored or captured states using the structural baseline.
- Classify results as `clone`, `near_duplicate`, or `distinct`.
- Persist captured states and comparisons.

## API

- `POST /api/v1/states/capture/`
- `POST /api/v1/states/compare/`
- `POST /api/v1/urls/compare/`
- `POST /api/detector/tree-kernel-vector/`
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

## structural_baseline:v1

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

Command-line usage:

```powershell
python manage.py compare_pages data/samples/page_a.html data/samples/page_c_near_duplicate.html --mode structural_baseline
```

## tree_kernel_vector:v2

`tree_kernel_vector:v2` is the second implementation phase. It is inspired by Corazza et al. (2021), where web pages are represented through DOM trees and compared with Tree Kernel functions.

This phase generates a 9-component similarity vector from:

- three DOM representations: `as_is`, `only_body`, and `only_body_no_scripts`;
- three kernel-style similarities: `subtree_kernel`, `subset_tree_kernel`, and `partial_tree_kernel`.

Output shape:

```json
{
  "version": "tree_kernel_vector:v2",
  "similarity_vector": {
    "as_is_subtree_kernel": 0.0,
    "as_is_subset_tree_kernel": 0.0,
    "as_is_partial_tree_kernel": 0.0,
    "only_body_subtree_kernel": 0.0,
    "only_body_subset_tree_kernel": 0.0,
    "only_body_partial_tree_kernel": 0.0,
    "only_body_no_scripts_subtree_kernel": 0.0,
    "only_body_no_scripts_subset_tree_kernel": 0.0,
    "only_body_no_scripts_partial_tree_kernel": 0.0
  }
}
```

The current kernel functions are initial functional approximations used to produce normalized values between `0` and `1`. They are implementation decisions and should not be reported as an exact reproduction of the paper formulas. The paper's SVM workflow is not implemented in this phase.

Command-line usage:

```powershell
python manage.py compare_pages data/samples/page_a.html data/samples/page_c_near_duplicate.html --mode tree_kernel_vector
```

Endpoint:

```text
POST /api/detector/tree-kernel-vector/
```

Request example:

```json
{
  "html_a": "<html><body><main><h1>A</h1></main></body></html>",
  "html_b": "<html><body><main><h1>B</h1></main></body></html>"
}
```

The next planned phase is `svm_classifier:v3`, which should train or integrate an SVM classifier over the 9-component vector using labelled data.

## Demo local de paginas near-duplicate

Las paginas locales de demostracion estan en `demo_pages/` y permiten probar los casos `clone`, `near_duplicate` y `distinct` con el baseline estructural.

Para capturar URLs locales, agrega manualmente en `.env` durante desarrollo:

```env
ALLOW_LOCAL_CAPTURE=True
```

Esta opcion esta desactivada por defecto y solo se aplica si `DJANGO_DEBUG=True`.

Levanta el servidor de paginas demo:

```powershell
cd C:\Users\RONALD\Desktop\near_duplicate_web_detector\demo_pages
python -m http.server 9000
```

Levanta Django en otra terminal:

```powershell
cd C:\Users\RONALD\Desktop\near_duplicate_web_detector
python manage.py runserver
```

Abre Swagger:

```text
http://127.0.0.1:8000/api/docs/
```

Endpoint recomendado:

```text
POST /api/v1/urls/compare/
```

Casos esperados:

- `producto_laptop.html` vs `producto_laptop.html`: `clone`.
- `producto_laptop.html` vs `producto_celular.html`: `near_duplicate`.
- `producto_laptop.html` vs `carrito.html`: `distinct`.

Consulta `demo_pages/README.md` para los payloads JSON completos.

## Tree Kernel Methodology Note

The paper describes Tree Kernel similarity vectors used as input features for an SVM classifier. The current phase implements `tree_kernel_vector:v2`, which generates the vector but does not train or execute the SVM classifier.

## Later Infrastructure Phase

- Add a Dockerfile for the Django API.
- Add Docker Compose services for the API and PostgreSQL.
- Include Playwright browser installation in the container image.
- Document containerized test and migration commands.
- Calibrate thresholds with a labelled dataset.
- Add `svm_classifier:v3` as an evidence-backed SVM classification workflow if the project aims to reproduce the paper more closely.

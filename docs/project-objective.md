# Project Objective

## General Objective

Develop a Django REST Framework API that captures the DOM of web pages, normalizes it, represents it as a tree, compares two web states, and classifies the comparison result as:

- `clone`
- `near_duplicate`
- `distinct`

## Research Objective

Implement and evaluate a method based on Tree Kernels to detect redundant web states in automated model inference and reduce unnecessary automated E2E tests.

## Academic Traceability

The project is based on the paper "Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference" by Corazza, Di Martino, Peron, and Starace.

The paper frames near-duplicate detection as a multiclass classification problem over pairs of web pages from the same application. It uses DOM tree representations and Tree Kernel similarity features to support the classification of web states as clone, near-duplicate, or distinct.

The required initial workflow is documented in `docs/initial-workflow.md`.

The distinction between original paper method, project adaptation, provisional baseline, proposed improvement, and future work is documented in `docs/methodology-traceability.md`.

## Current Implementation

The current implementation provides:

- URL capture through a dedicated Playwright service.
- DOM normalization through a dedicated BeautifulSoup/lxml service.
- Persistence of captured web states.
- Persistence of comparisons.
- A structural baseline for initial validation.
- Tree Kernel services for STK, SSTK, PTK, and a combined score.
- A 9-component `tree_kernel_vector:v2` generator.
- Import of labelled external dataset pairs into PostgreSQL.
- Optional live URL HTML hydration for imported pairs when original DOM snapshots are absent.
- `svm_classifier:v3` training, evaluation, artifact storage, and prediction.
- API-level algorithm selection.
- Configurable provisional thresholds.
- Tests for API behavior, normalization, persistence, baseline classification, Tree Kernel behavior, dataset import, feature generation, and SVM workflow.
- OpenAPI schema generation with drf-spectacular.

## Later Infrastructure Phase

Docker and Docker Compose are planned for a later phase. That phase should add containerized execution for the Django API, PostgreSQL, Playwright browser dependencies, migrations, and tests. They are not part of the current implementation boundary.

## Boundary

The structural baseline must not be described as a Tree Kernel implementation. It is an engineering baseline used to validate the system architecture and test strategy.

The current Tree Kernel services are project implementation artifacts. They must be clearly separated from the exact paper methodology until the canonical source has been reviewed completely.

The paper's reported workflow uses Tree Kernel similarity vectors with an SVM classifier. The current implementation includes an SVM workflow, but its current local artifact was trained from live-URL hydrated HTML rather than original paper dataset DOM snapshots. The comparison API also applies direct threshold classification to similarity scores; this remains a project decision and requires calibration with a labelled dataset.

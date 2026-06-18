# Project Objective

## General Objective

Develop a Django REST Framework API that captures the DOM of web pages, normalizes it, represents it as a tree, compares two web states, and classifies the comparison result as:

- `clone`
- `near_duplicate`
- `distinct`

## Final Research Objective

Implement a method based on Tree Kernels to detect redundant web states in automated model inference and reduce unnecessary automated E2E tests.

## Academic Traceability

The project is based on the paper "Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference" by Corazza, Di Martino, Peron, and Starace.

The paper frames near-duplicate detection as a multiclass classification problem over pairs of web pages from the same application. It uses DOM tree representations and Tree Kernel similarity features to support the classification of web states as clone, near-duplicate, or distinct.

The required initial workflow is documented in `docs/initial-workflow.md`.

The distinction between original paper method, project adaptation, provisional baseline, proposed improvement, and future work is documented in `docs/methodology-traceability.md`.

## Current Iteration

The current implementation does not include real Tree Kernels. It provides:

- URL capture through a dedicated Playwright service.
- DOM normalization through a dedicated BeautifulSoup/lxml service.
- Persistence of captured web states.
- Persistence of comparisons.
- A structural baseline for initial validation.
- Configurable provisional thresholds.
- Tests for API behavior, normalization, persistence, and baseline classification.
- OpenAPI schema generation with drf-spectacular.

## Later Infrastructure Phase

Docker and Docker Compose are planned for a later phase. That phase should add containerized execution for the Django API, PostgreSQL, Playwright browser dependencies, migrations, and tests. They are not part of the current implementation boundary.

## Boundary

Tree Kernels must not be implemented in the current phase. The structural baseline must not be described as a Tree Kernel implementation. It is a temporary engineering baseline used to validate the system architecture and test strategy before implementing the final research method.

Only the initial structural baseline is permitted in the current phase.

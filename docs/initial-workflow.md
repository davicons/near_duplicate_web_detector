# Required Initial Workflow

This project must follow the steps below before algorithmic or architectural implementation work. The workflow preserves academic traceability with the source paper and prevents unsupported methodological assumptions.

No formulas, results, parameters, datasets, thresholds, metrics, or experimental details may be attributed to the paper unless they are explicitly present in the paper. Engineering-only decisions must be labelled as implementation decisions.

## Steps

1. Inspect the repository.
2. Read the complete paper.
3. Analyze its methodology.
4. Identify the algorithms and kernels used.
5. Document reproducible elements.
6. Define requirements.
7. Design the architecture.
8. Create or update the functional project skeleton.
9. Implement only an initial structural baseline.

## Current Status

The repository has an initial functional skeleton with Django REST Framework, PostgreSQL runtime configuration, Playwright capture service, BeautifulSoup/lxml DOM normalization, a structural baseline, persistence models, OpenAPI generation, and tests.

The next academic documentation task is to read and document the paper from the local source file before changing algorithms:

`docs/papers/source/paper-tree-kernels.pdf`

Scientific documentation status is tracked in `docs/scientific-documentation.md`.

## Constraint

Tree Kernels must not be implemented in the current phase. The current similarity method remains an initial structural baseline and must not be described as a Tree Kernel.

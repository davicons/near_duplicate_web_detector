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
9. Implement an initial structural baseline before adding Tree Kernel functionality.

## Current Status

The repository has a functional skeleton with Django REST Framework, PostgreSQL runtime configuration, Playwright capture service, BeautifulSoup/lxml DOM normalization, persistence models, OpenAPI generation, and tests.

Current implementation status:

- The structural baseline is implemented as `structural_baseline_v1`.
- Tree Kernel services are implemented as STK, SSTK, PTK, and a combined Tree Kernel service.
- The comparison API exposes algorithm selection and currently defaults to `structural_baseline_v1`.
- `tree_kernel_vector:v2` generates a 9-component vector from 3 DOM representations and 3 kernel-style similarities.
- `svm_classifier:v3` imports labelled pairs, persists feature vectors, trains an SVM, stores a joblib artifact, and exposes prediction.
- The current local SVM artifact was trained from 61 DS pairs hydrated from live URLs because the included external `.db` files do not contain original DOM snapshots.

The next academic documentation task is to read and document the canonical paper source and reconcile the implemented algorithms with evidence-backed methodology:

`docs/papers/source/paper-tree-kernels.pdf`

Scientific documentation status is tracked in `docs/scientific-documentation.md`.

## Methodology Constraint

The structural baseline must not be described as a Tree Kernel.

The current Tree Kernel services must be documented as project implementation. They must not be presented as a full reproduction of the paper until the canonical source has been reviewed and the implementation has been checked against the paper's exact method.

The paper's reported evaluation uses Tree Kernel similarity vectors with an SVM classifier. The current project implements an SVM adaptation over persisted vectors, while the comparison API still supports direct threshold classification as an implementation decision.

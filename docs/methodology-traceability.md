# Methodology Traceability

This document separates paper methodology from project implementation decisions. No formula, result, parameter, dataset, threshold, metric, or experimental detail may be attributed to the paper unless it is explicitly present in the paper and cited in the corresponding academic documentation.

The scientific documentation entry point is `docs/scientific-documentation.md`.

## Categories

| Category | Meaning | Current Project Use |
| --- | --- | --- |
| Original paper method | Elements explicitly described by the source paper. | DOM tree representation, STK/SSTK/PTK Tree Kernel functions, similarity vectors, and SVM-based classification are documented from the current paper analysis. Complete canonical-source extraction remains pending. |
| Project adaptation | Engineering choices made to build the academic API around the paper topic. | Django REST Framework API, persistence models, services, OpenAPI, security validation, PostgreSQL runtime configuration, direct threshold classification, and algorithm selection through API payloads. |
| Provisional baseline | Structural method kept as an initial comparator and validation mechanism. | Structural baseline using tag frequencies, node count, maximum depth, parent-child relations, and tag-sequence similarity. It must not be called Tree Kernel. |
| Tree Kernel implementation | Code-level implementation of Tree Kernel services in the project. | STK, SSTK, PTK, and combined Tree Kernel service are implemented and exposed by the API. |
| Tree Kernel vector v2 | Project adaptation inspired by the paper's Tree Kernel similarity-vector workflow. | `tree_kernel_vector:v2` generates 9 normalized similarity components from 3 DOM representations and 3 kernel-style functions. It does not train or execute the paper's SVM classifier. |
| Proposed improvement | Ideas that extend or improve the current project but are not yet implemented. | Calibration workflow, benchmarking, canonical paper verification, SVM classifier workflow, and more complete evaluation once datasets are documented. |
| Future work | Work intentionally deferred from the current implementation. | Docker/Compose, dataset calibration, broader ISO/IEC 25010 evidence, production hardening, and closer reproduction of the paper's SVM-based workflow. |

## Current Boundary

The current codebase no longer contains only the provisional structural baseline. It includes:

- `structural_baseline_v1`
- `tree_kernel_stk_v1`
- `tree_kernel_sstk_v1`
- `tree_kernel_ptk_v1`
- `tree_kernel_combined_v1`
- `tree_kernel_vector:v2`

The comparison API defaults to `tree_kernel_combined_v1`.

Methodology boundary: the paper's reported approach uses Tree Kernel similarity vectors as features for an SVM classifier. The project's current `tree_kernel_combined_v1` directly normalizes and combines kernel values, then applies threshold classification. This is an implementation decision and must not be reported as the exact paper methodology.

`tree_kernel_vector:v2` generates the 9-component vector separately from classification. Its current kernel computations are initial functional approximations for software validation and must be refined against the confirmed paper source before being reported as a faithful implementation of STK, SSTK, or PTK formulas.

## Required Evidence Rule

For every future algorithmic claim, record:

- paper section or page;
- exact concept extracted;
- whether it belongs to the original paper method, project adaptation, provisional baseline, proposed improvement, or future work;
- implementation status;
- test or evidence file.

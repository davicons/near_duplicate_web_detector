# Methodology Traceability

This document separates paper methodology from project implementation decisions. No formula, result, parameter, dataset, threshold, metric, or experimental detail may be attributed to the paper unless it is explicitly present in the paper and cited in the corresponding academic documentation.

The scientific documentation entry point is `docs/scientific-documentation.md`.

## Categories

| Category | Meaning | Current Project Use |
| --- | --- | --- |
| Original paper method | Elements explicitly described by the source paper. | Must be documented only after reading and extracting evidence from the paper. |
| Project adaptation | Engineering choices made to build the academic API around the paper topic. | Django REST Framework API, persistence models, services, OpenAPI, security validation, and PostgreSQL runtime configuration. |
| Provisional baseline | Temporary method used before implementing Tree Kernels. | Structural baseline using tag frequencies, node count, maximum depth, parent-child relations, and tag-sequence similarity. It must not be called Tree Kernel. |
| Proposed improvement | Ideas that extend or improve the current project but are not yet implemented. | Future Tree Kernel implementation, calibration workflow, benchmarking, and more complete evaluation once paper evidence and datasets are documented. |
| Future work | Work intentionally deferred from the current phase. | Docker/Compose, real Tree Kernels, dataset calibration, broader ISO/IEC 25010 evidence, and production hardening. |

## Current Boundary

The current phase implements only the provisional structural baseline. The final objective remains a Tree Kernel-based method for redundant state detection, but Tree Kernels must not be implemented yet.

## Required Evidence Rule

For every future algorithmic claim, record:

- paper section or page;
- exact concept extracted;
- whether it belongs to the original paper method, project adaptation, provisional baseline, proposed improvement, or future work;
- implementation status;
- test or evidence file.

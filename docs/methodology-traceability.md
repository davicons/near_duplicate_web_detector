# Methodology Traceability

This document separates paper methodology from project implementation decisions. No formula, result, parameter, dataset, threshold, metric, or experimental detail may be attributed to the paper unless it is explicitly present in the paper and cited in the corresponding academic documentation.

The scientific documentation entry point is `docs/scientific-documentation.md`.

## Categories

| Category | Meaning | Current Project Use |
| --- | --- | --- |
| Original paper method | Elements explicitly described by the source paper. | DOM tree representation, STK/SSTK/PTK Tree Kernel functions, similarity vectors, and SVM-based classification are documented from the current paper analysis. Complete canonical-source extraction remains pending. |
| Project adaptation | Engineering choices made to build the academic API around the paper topic. | Django REST Framework API, persistence models, services, OpenAPI, security validation, PostgreSQL runtime configuration, direct threshold classification, algorithm selection through API payloads, live URL HTML hydration, and SVM artifact management. |
| Provisional baseline | Structural method kept as an initial comparator and validation mechanism. | Structural baseline using tag frequencies, node count, maximum depth, parent-child relations, and tag-sequence similarity. It must not be called Tree Kernel. |
| Tree Kernel implementation | Code-level implementation of Tree Kernel services in the project. | STK, SSTK, PTK, and combined Tree Kernel service are implemented and exposed by the API. |
| Tree Kernel vector v2 | Project adaptation inspired by the paper's Tree Kernel similarity-vector workflow. | `tree_kernel_vector:v2` generates 9 normalized similarity components from 3 DOM representations and 3 kernel-style functions. Current tree-size limits are engineering safeguards, not paper parameters. |
| SVM classifier v3 | Project adaptation of the supervised classification stage motivated by the paper. | `svm_classifier:v3` imports labelled pairs into PostgreSQL, stores 9-component vectors, trains an SVM, records metrics, saves a joblib artifact, and predicts `clone`, `near_duplicate`, or `distinct`. |
| Proposed improvement | Ideas that extend or improve the current project but are not yet implemented. | Calibration workflow, benchmarking, canonical paper verification, exact Tree Kernel reconciliation, and more complete DS/SS/TS evaluation once original DOM/HTML snapshots are available. |
| Future work | Work intentionally deferred from the current implementation. | Docker/Compose, dataset calibration, broader ISO/IEC 25010 evidence, production hardening, and closer reproduction of the paper's SVM-based workflow. |

## Current Boundary

The current codebase no longer contains only the provisional structural baseline. It includes:

- `structural_baseline_v1`
- `tree_kernel_stk_v1`
- `tree_kernel_sstk_v1`
- `tree_kernel_ptk_v1`
- `tree_kernel_combined_v1`
- `tree_kernel_vector:v2`
- `svm_classifier:v3`

The comparison API defaults to `structural_baseline_v1`. Tree Kernel comparison services remain selectable through explicit algorithm parameters.

Methodology boundary: the paper's reported approach uses Tree Kernel similarity vectors as features for an SVM classifier. The project's current `tree_kernel_combined_v1` directly normalizes and combines kernel values, then applies threshold classification. This is an implementation decision and must not be reported as the exact paper methodology.

`tree_kernel_vector:v2` generates the 9-component vector separately from classification. Its current kernel computations are initial functional approximations for software validation and must be refined against the confirmed paper source before being reported as a faithful implementation of STK, SSTK, or PTK formulas.

`svm_classifier:v3` uses persisted `tree_kernel_vector:v2` features for supervised classification. Macro-F1, confusion matrix, and class distribution are recorded as project evaluation artifacts. A local artifact exists at `artifacts/models/svm_classifier_v3.joblib`, trained from 61 DS pairs hydrated from live URLs. This phase still depends on original DOM/HTML snapshots and reconciliation of the current kernel approximations with the paper before claiming exact reproduction.

Near-Duplicate Study DataSet label adaptation: observed `HUMAN_CLASSIFICATION` values are mapped as `0 -> clone`, `1 -> near_duplicate`, and `2 -> distinct`; `-1` is treated as unlabeled and is not imported as a supervised class. This is a project dataset-ingestion decision and must remain traceable separately from paper methodology.

The inspected `DS.db`, `SS.db`, and `TS.db` files store state references and precomputed metrics, not raw DOM/HTML content. The project therefore imports labelled pair references first and requires DOM/HTML upload through the detector API before `tree_kernel_vector:v2` features can be generated for SVM training.

When state URLs are available in the external dataset, the project can hydrate pair HTML from the current live URLs through `hydrate_dataset_pair_html`. This is an implementation adaptation for local training only. It must not be reported as a recovery of the original crawled DOM snapshots or as paper methodology.

## Current Local Training Evidence

The latest local SVM run used the following project artifacts:

- Source database: `data/near_duplicate_dataset/DS.db`.
- Imported labelled DS pairs: `965`.
- Hydrated live-URL HTML pairs: `61`.
- Persisted feature vectors: `61` rows in `KernelFeatureVector`.
- Model artifact: `artifacts/models/svm_classifier_v3.joblib`.
- Evaluation report: `data/ml/reports/svm_evaluation_ds.json`.
- Training split metrics: `accuracy = 0.5385`, `macro_f1 = 0.3988`.
- DS feature-set evaluation metrics: `accuracy = 0.5574`, `macro_f1 = 0.4165`.

These metrics are project evidence only. They must not be compared directly to the paper's Table 3 because the local run uses hydrated live HTML rather than the original dataset DOM snapshots and uses current project kernel approximations.

## Required Evidence Rule

For every future algorithmic claim, record:

- paper section or page;
- exact concept extracted;
- whether it belongs to the original paper method, project adaptation, provisional baseline, proposed improvement, or future work;
- implementation status;
- test or evidence file.

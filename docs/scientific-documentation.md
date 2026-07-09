# Scientific Documentation

## Source Paper

Primary paper:

`Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference`

Bibliographic reference:

Corazza, A., Di Martino, S., Peron, A., & Starace, L. L. L. (2021). *Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference*. arXiv:2108.13322. Source: [arXiv](https://arxiv.org/abs/2108.13322)

Expected local source path:

`docs/papers/source/paper-tree-kernels.pdf`

Current status: the expected local source file has not been found in the repository. A PDF exists at `docs/quality/paper 3.pdf` and has been read as the local working source for current documentation, but it has not been moved to or confirmed at the canonical project path.

## Evidence Policy

No formula, result, parameter, dataset, threshold, metric, or experimental detail may be attributed to the paper unless it has been extracted from the confirmed source paper and documented with traceability.

Every scientific claim must include:

- source file;
- page or section;
- extracted concept;
- project category;
- implementation status;
- evidence or test artifact.

## Scientific Categories

| Category | Description | Current Status |
| --- | --- | --- |
| Original paper method | Method, algorithms, kernels, datasets, parameters, and results explicitly reported by the paper. | Partially documented from abstract and local PDF excerpts; complete canonical-source review remains pending. |
| Project adaptation | Engineering adaptation implemented in this Django REST Framework project. | Django REST Framework API, capture, normalization, persistence, OpenAPI, structural baseline, Tree Kernel services, vector generation, dataset import, live URL hydration, and SVM artifact workflow implemented. |
| Provisional baseline | Initial structural method used to validate the architecture. | Implemented as `structural_baseline_v1` and still available as an API option. |
| Tree Kernel implementation | Project implementation of STK, SSTK, PTK, and a combined Tree Kernel service. | Implemented in code and exposed through the comparison API. |
| Proposed improvement | Improvements that may be derived after paper analysis. | Dataset calibration, benchmark workflow, exact kernel reconciliation, and evaluation with original DOM snapshots remain pending. |
| Future work | Deferred implementation and infrastructure tasks. | Docker/Compose, labelled calibration, broader evaluation, and closer paper reproduction. |

## Current Scientific Scope

The current implementation includes:

- defining the research objective;
- creating traceability rules;
- creating the software skeleton;
- implementing a provisional structural baseline;
- implementing Tree Kernel services for STK, SSTK, PTK, and a combined score;
- exposing algorithm selection through the comparison API;
- generating a 9-component `tree_kernel_vector:v2` feature vector;
- importing labelled external dataset pairs into PostgreSQL;
- hydrating imported pairs from live URLs when URLs are available;
- training and evaluating `svm_classifier:v3` over persisted vectors;
- preparing the documentation structure for continued paper extraction.

Methodology boundary: the paper describes Tree Kernel similarity vectors used with an SVM classifier. The project now implements both direct threshold classification for comparison endpoints and an SVM classifier over persisted vectors. Direct threshold classification, live URL hydration, tree-size execution safeguards, and current kernel approximations are project implementation decisions, not paper-reported evaluation procedure.

## Reproducible Elements Register

| Element | Category | Source Evidence | Current Status |
| --- | --- | --- | --- |
| DOM capture | Project adaptation | Not a paper claim in current docs. | Implemented with Playwright service. |
| DOM normalization | Project adaptation | Not a paper claim in current docs. | Implemented with BeautifulSoup/lxml service. |
| Structural baseline | Provisional baseline | Not paper method. | Implemented as `structural_baseline_v1`. |
| STK, SSTK, PTK services | Tree Kernel implementation / project adaptation | Paper identifies STK, SSTK, and PTK as the considered Tree Kernel functions. | Implemented in `services/similarity/tree_kernels.py`. |
| Combined Tree Kernel score | Project adaptation | Paper combines Tree Kernel functions and DOM representation strategies into similarity vectors; the current direct combined score is an engineering adaptation. | Implemented as `tree_kernel_combined_v1`. |
| 9-component Tree Kernel vector | Project adaptation | Paper motivates similarity vectors over DOM representations and Tree Kernel functions. | Implemented as `tree_kernel_vector:v2`; current tree limits are execution safeguards, not paper parameters. |
| SVM classifier v3 | Project adaptation / supervised classifier stage | Paper reports SVM classification over Tree Kernel similarity vectors. | Implemented as `svm_classifier:v3` using PostgreSQL-persisted vectors and joblib artifacts; local artifact trained from 61 hydrated DS pairs; exact reproduction still requires source-paper and dataset-snapshot reconciliation. |
| Threshold classification | Project adaptation | Not the paper's reported SVM procedure. | Implemented with configurable thresholds; calibration required. |
| SVM classifier workflow | Original paper method / project adaptation | Paper reports SVM over Tree Kernel similarity vectors. | Implemented as `svm_classifier:v3` over PostgreSQL-persisted features; local artifact exists; exact reproduction remains pending. |
| Threshold calibration | Future work | Pending labelled dataset and calibration procedure. | Not implemented. |

## Pending Scientific Tasks

1. Place or confirm the paper at `docs/papers/source/paper-tree-kernels.pdf`.
2. Read the complete canonical paper source.
3. Extract methodology, algorithms, kernels, datasets, parameters, and results with page/section references.
4. Reconcile the implemented Tree Kernel services with evidence-backed formulas and limitations.
5. Obtain or reconstruct original DOM/HTML snapshots for DS, SS, and TS before claiming paper-level reproduction.
6. Reconcile the current SVM workflow with the exact paper procedure and replication package.
7. Calibrate thresholds if direct-threshold comparison remains part of the project adaptation.

The paper analysis document is `docs/papers/paper-analysis.md`.

The current analyzed problem statement is derived from the paper abstract and concerns near-duplicate states produced during automated crawling-based model inference of web applications.

The paper objective is documented in `docs/papers/paper-analysis.md` and is limited to the proposed near-duplicate detection technique for improving model inference with Tree Kernel functions over DOM tree representations.

The methodology section in `docs/papers/paper-analysis.md` is currently limited to the abstract-level evidence available from arXiv.

The Tree Kernels used by the paper are documented in `docs/papers/paper-analysis.md` as STK, SSTK, and PTK, extracted from the local PDF copy currently stored at `docs/quality/paper 3.pdf`.

The output classes are documented there as `clone`, `distinct`, and `near-duplicate`, matching the paper's multiclass formulation.

The reported metric documented there is macro-averaged F1 for the preliminary classification experiments.

The reported results documented there show TK-based SVM as the best performer in the preliminary evaluation, with scores of 0.58 on SS, 0.68 on TS, and 0.63 average.

## Current Local SVM Evidence

The current workspace includes an operational `svm_classifier:v3` artifact trained from the available local dataset files after engineering-only live URL hydration.

Evidence:

- Import command: `python manage.py import_near_duplicate_dataset data/near_duplicate_dataset/DS.db --source DS`.
- Hydration command: `python manage.py hydrate_dataset_pair_html --source DS --limit 120 --timeout 5`.
- Feature command: `python manage.py build_kernel_features --source DS --batch-size 1`.
- Training command: `python manage.py train_svm_classifier --source DS --no-grid-search`.
- Evaluation command: `python manage.py evaluate_svm_classifier --source DS --report data/ml/reports/svm_evaluation_ds.json`.
- Model artifact: `artifacts/models/svm_classifier_v3.joblib`.
- Evaluation report: `data/ml/reports/svm_evaluation_ds.json`.
- Imported DS labelled pairs: `965`.
- Hydrated DS pairs: `61`.
- Persisted feature vectors: `61`.
- Training split metrics: `accuracy = 0.5385`, `macro_f1 = 0.3988`.
- DS feature-set evaluation metrics: `accuracy = 0.5574`, `macro_f1 = 0.4165`.

These are project-local results. They are not the paper results and must not be used as evidence that the paper's Table 3 has been reproduced.

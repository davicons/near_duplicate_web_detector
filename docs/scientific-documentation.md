# Scientific Documentation

## Source Paper

Primary paper:

`Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference`

Bibliographic reference:

Corazza, A., Di Martino, S., Peron, A., & Starace, L. L. L. (2021). *Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference*. arXiv:2108.13322. Source: [arXiv](https://arxiv.org/abs/2108.13322)

Expected local source path:

`docs/papers/source/paper-tree-kernels.pdf`

Current status: the expected local source file has not been found in the repository. A PDF exists at `docs/quality/paper 3.pdf`, but it has not been confirmed as the canonical source for this project.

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
| Project adaptation | Engineering adaptation implemented in this Django REST Framework project. | Django REST Framework API, capture, normalization, persistence, OpenAPI, structural baseline, and Tree Kernel services implemented. |
| Provisional baseline | Initial structural method used to validate the architecture. | Implemented as `structural_baseline_v1` and still available as an API option. |
| Tree Kernel implementation | Project implementation of STK, SSTK, PTK, and a combined Tree Kernel service. | Implemented in code and exposed through the comparison API. |
| Proposed improvement | Improvements that may be derived after paper analysis. | Dataset calibration, benchmark workflow, and SVM-based classification remain pending. |
| Future work | Deferred implementation and infrastructure tasks. | Docker/Compose, labelled calibration, broader evaluation, and closer paper reproduction. |

## Current Scientific Scope

The current implementation includes:

- defining the research objective;
- creating traceability rules;
- creating the software skeleton;
- implementing a provisional structural baseline;
- implementing Tree Kernel services for STK, SSTK, PTK, and a combined score;
- exposing algorithm selection through the comparison API;
- preparing the documentation structure for continued paper extraction.

Methodology boundary: the paper describes Tree Kernel similarity vectors used with an SVM classifier. The current API classifies direct similarity scores using configurable thresholds. That direct threshold classification is a project implementation decision, not a paper-reported evaluation procedure.

## Reproducible Elements Register

| Element | Category | Source Evidence | Current Status |
| --- | --- | --- | --- |
| DOM capture | Project adaptation | Not a paper claim in current docs. | Implemented with Playwright service. |
| DOM normalization | Project adaptation | Not a paper claim in current docs. | Implemented with BeautifulSoup/lxml service. |
| Structural baseline | Provisional baseline | Not paper method. | Implemented as `structural_baseline_v1`. |
| STK, SSTK, PTK services | Tree Kernel implementation / project adaptation | Paper identifies STK, SSTK, and PTK as the considered Tree Kernel functions. | Implemented in `services/similarity/tree_kernels.py`. |
| Combined Tree Kernel score | Project adaptation | Paper combines Tree Kernel functions and DOM representation strategies into similarity vectors; the current direct combined score is an engineering adaptation. | Implemented as `tree_kernel_combined_v1`. |
| 9-component Tree Kernel vector | Project adaptation | Paper motivates similarity vectors over DOM representations and Tree Kernel functions. | Implemented as `tree_kernel_vector:v2`; SVM classification is not implemented in this phase. |
| Threshold classification | Project adaptation | Not the paper's reported SVM procedure. | Implemented with configurable thresholds; calibration required. |
| SVM classifier workflow | Original paper method / future work | Paper reports SVM over Tree Kernel similarity vectors. | Not implemented. |
| Threshold calibration | Future work | Pending labelled dataset and calibration procedure. | Not implemented. |

## Pending Scientific Tasks

1. Place or confirm the paper at `docs/papers/source/paper-tree-kernels.pdf`.
2. Read the complete canonical paper source.
3. Extract methodology, algorithms, kernels, datasets, parameters, and results with page/section references.
4. Reconcile the implemented Tree Kernel services with evidence-backed formulas and limitations.
5. Calibrate thresholds or implement an SVM workflow if the project goal is closer reproduction of the paper.

The paper analysis document is `docs/papers/paper-analysis.md`.

The current analyzed problem statement is derived from the paper abstract and concerns near-duplicate states produced during automated crawling-based model inference of web applications.

The paper objective is documented in `docs/papers/paper-analysis.md` and is limited to the proposed near-duplicate detection technique for improving model inference with Tree Kernel functions over DOM tree representations.

The methodology section in `docs/papers/paper-analysis.md` is currently limited to the abstract-level evidence available from arXiv.

The Tree Kernels used by the paper are documented in `docs/papers/paper-analysis.md` as STK, SSTK, and PTK, extracted from the local PDF copy currently stored at `docs/quality/paper 3.pdf`.

The output classes are documented there as `clone`, `distinct`, and `near-duplicate`, matching the paper's multiclass formulation.

The reported metric documented there is macro-averaged F1 for the preliminary classification experiments.

The reported results documented there show TK-based SVM as the best performer in the preliminary evaluation, with scores of 0.58 on SS, 0.68 on TS, and 0.63 average.

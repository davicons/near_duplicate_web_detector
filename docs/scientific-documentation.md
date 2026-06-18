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
| Original paper method | Method, algorithms, kernels, datasets, parameters, and results explicitly reported by the paper. | Pending complete paper reading. |
| Project adaptation | Engineering adaptation implemented in this Django REST Framework project. | Initial API skeleton implemented. |
| Provisional baseline | Initial structural method used only to validate the architecture before Tree Kernels. | Implemented as `structural_baseline_v1`. |
| Proposed improvement | Improvements that may be derived after paper analysis. | Pending paper analysis. |
| Future work | Deferred implementation and infrastructure tasks. | Docker/Compose, real Tree Kernels, calibration, and broader evaluation. |

## Current Scientific Scope

The current iteration is limited to:

- defining the research objective;
- creating traceability rules;
- creating the software skeleton;
- implementing only a provisional structural baseline;
- preparing the documentation structure for later paper extraction.

Tree Kernels are not implemented in this phase.

## Reproducible Elements Register

| Element | Category | Source Evidence | Current Status |
| --- | --- | --- | --- |
| DOM capture | Project adaptation | Not a paper claim in current docs. | Implemented with Playwright service. |
| DOM normalization | Project adaptation | Not a paper claim in current docs. | Implemented with BeautifulSoup/lxml service. |
| Structural baseline | Provisional baseline | Not paper method. | Implemented. |
| Tree Kernel method | Original paper method / future work | Pending extraction from confirmed paper source. | Not implemented. |
| Threshold calibration | Future work | Pending dataset and paper evidence. | Not implemented. |

## Pending Scientific Tasks

1. Place or confirm the paper at `docs/papers/source/paper-tree-kernels.pdf`.
2. Read the complete paper.
3. Extract methodology, algorithms, kernels, datasets, parameters, and results with page/section references.
4. Update `docs/methodology-traceability.md` with evidence.
5. Define reproducible elements that can be implemented without inventing unsupported details.

The paper analysis document is `docs/papers/paper-analysis.md`.

The current analyzed problem statement is derived from the paper abstract and concerns near-duplicate states produced during automated crawling-based model inference of web applications.

The paper objective is documented in `docs/papers/paper-analysis.md` and is limited to the proposed near-duplicate detection technique for improving model inference with Tree Kernel functions over DOM tree representations.

The methodology section in `docs/papers/paper-analysis.md` is currently limited to the abstract-level evidence available from arXiv.

The Tree Kernels used by the paper are documented in `docs/papers/paper-analysis.md` as STK, SSTK, and PTK, extracted from the local PDF copy currently stored at `docs/quality/paper 3.pdf`.

The output classes are documented there as `clone`, `distinct`, and `near-duplicate`, matching the paper's multiclass formulation.

The reported metric documented there is macro-averaged F1 for the preliminary classification experiments.

The reported results documented there show TK-based SVM as the best performer in the preliminary evaluation, with scores of 0.58 on SS, 0.68 on TS, and 0.63 average.

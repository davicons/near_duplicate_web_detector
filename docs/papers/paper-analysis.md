# Paper Analysis

## Paper

Title: `Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference`

Expected source file:

`docs/papers/source/paper-tree-kernels.pdf`

Status: pending confirmation of the local source file. Do not complete methodological claims in this document until the confirmed paper has been read completely.

## Bibliographic Reference

Corazza, A., Di Martino, S., Peron, A., & Starace, L. L. L. (2021). *Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference*. arXiv:2108.13322. Source: [arXiv](https://arxiv.org/abs/2108.13322)

## Analysis Rules

- Do not invent formulas, results, parameters, datasets, thresholds, metrics, or experimental details.
- Record page or section evidence for every extracted claim.
- Distinguish clearly between original paper method, project adaptation, provisional baseline, proposed improvement, and future work.
- Do not describe the provisional baseline as a Tree Kernel method.
- Clearly separate the implemented Tree Kernel services from the exact paper methodology.

## 1. Research Problem

In automated exploration of web applications, crawling-based model inference can produce models with many near-duplicate states. These states correspond to slightly different pages that actually represent the same feature, which negatively affects model-based testing tasks such as test case generation.

Evidence:

- Source file: [arXiv 2108.13322](https://arxiv.org/abs/2108.13322)
- Section: Abstract
- Extracted concept: near-duplicate states increase model size, running time, and coverage-related costs in subsequent testing tasks.

## 2. Objective

The paper's objective is to propose a near-duplicate detection technique that improves web application model inference by using Tree Kernel functions over DOM tree representations of web pages.

Evidence:

- Source file: [arXiv 2108.13322](https://arxiv.org/abs/2108.13322)
- Section: Abstract
- Extracted concept: the proposed technique aims to detect near-duplicate web pages and improve model inference.

## 3. Methodology

The methodology described in the abstract is based on representing web pages as tree-structured DOM objects, applying Tree Kernel functions to compute similarity, and evaluating the approach through preliminary classification experiments on a manually annotated dataset of web page pairs.

Evidence:

- Source file: [arXiv 2108.13322](https://arxiv.org/abs/2108.13322)
- Section: Abstract
- Extracted concept: DOM trees are used as the input representation; Tree Kernels are used for similarity; the method is evaluated with preliminary classification experiments on about 100k manually annotated pairs.

## 4. Original Method From The Paper

Pending extraction from the confirmed paper source.

Evidence:

- Source file: pending.
- Page/section: pending.

## 5. Algorithms And Kernels Used

The paper uses three Tree Kernel variants as the core similarity functions:

- Subtree Kernels (STK)
- Subset Tree Kernels (SSTK)
- Partial Tree Kernels (PTK)

The abstract and body indicate that the proposed approach combines these Tree Kernel functions to compute similarity over tree-structured DOM representations of web pages.

Evidence:

- Source file: [paper 3.pdf](../quality/paper%203.pdf)
- Section: Sections 3.1 and 3.2
- Extracted concept: the proposed approach combines a subtree kernel, a subset-tree kernel, and a partial tree kernel.

## 6. Dataset And Experimental Setup

The abstract reports a freely available massive dataset of about 100k manually annotated web page pairs used for preliminary classification experiments.

Evidence:

- Source file: [arXiv 2108.13322](https://arxiv.org/abs/2108.13322)
- Section: Abstract
- Extracted concept: about 100k manually annotated web page pairs were used for preliminary classification experiments.

## 7. Output Classes

The paper frames the task as a multiclass classification problem with three output classes:

- Clone
- Distinct
- Near-duplicate

The paper defines them as follows:

- `Clone`: no semantic, functional, or perceptible difference between the two pages.
- `Distinct`: any semantic or functional difference between the two pages.
- `Near-duplicate`: noticeable differences, but the overall functionality being exposed is the same.

Evidence:

- Source file: [paper 3.pdf](../quality/paper%203.pdf)
- Section: 3
- Extracted concept: the task is framed as a multiclass classification problem with `clone`, `distinct`, and `near-duplicate`.

## 8. Reported Results

The abstract states that preliminary results show the proposed Tree Kernel approach performs better than state-of-the-art techniques in the near-duplicate detection classification task.

Evidence:

- Source file: [arXiv 2108.13322](https://arxiv.org/abs/2108.13322)
- Section: Abstract
- Extracted concept: the proposed approach performs better than state-of-the-art techniques in the near-duplicate detection classification task.

## 9. Metrics

The paper evaluates the preliminary experiments using macro-averaged F1 classification score.

Evidence:

- Source file: [paper 3.pdf](../quality/paper%203.pdf)
- Section: 4.2 and Table 3
- Extracted concept: macro-averaged F1 is the reported classification metric.

## 10. Results

The preliminary evaluation reports that the TK-based SVM achieved the best macro-averaged F1 among the compared techniques. The table in the paper reports scores of 0.58 on SS, 0.68 on TS, and 0.63 on Average for the TK-based SVM. The discussion states that this corresponds to a 5% improvement over PDiff on SS and a 1% improvement on TS, and approximately a 10% improvement over the best DOM-based techniques.

Evidence:

- Source file: [paper 3.pdf](../quality/paper%203.pdf)
- Section: 4.3 and Table 3
- Extracted concept: TK-based SVM outperforms all baseline techniques in the preliminary evaluation; reported scores are 0.58 SS, 0.68 TS, 0.63 average.

## 11. Limitations

The paper identifies limitations mainly in terms of external and internal validity. The dataset is composed mostly of page pairs from nine open-source web applications, which may limit generalization to complex commercial systems. The annotations are manually created, which introduces unavoidable subjectivity, even though the authors mitigated this by creating the ground truth independently and then discussing disagreements to reach agreement.

Evidence:

- Source file: [paper 3.pdf](../quality/paper%203.pdf)
- Section: 4.4
- Extracted concept: generalizability is limited by the composition of the dataset and by manually created annotations.

## 12. DOM Representation

The paper represents each web page through its tree-structured DOM representation, which is the natural input for Tree Kernel-based similarity computation.

Evidence:

- Source file: [arXiv 2108.13322](https://arxiv.org/abs/2108.13322)
- Section: Abstract
- Extracted concept: a web page can be naturally represented by its tree-structured DOM representation.

## 13. Reproducible Elements

| Element | Evidence | Reproducibility Status | Notes |
| --- | --- | --- | --- |
| DOM-based state representation | Abstract | Supported | The paper uses tree-structured DOM representations. |
| Tree Kernel functions | Sections 3.1 and 3.2 | Partially implemented | STK, SSTK, and PTK services exist in code. Canonical-source verification is still required. |
| SVM classification workflow | Section 4.2 | Not implemented | The current project uses direct threshold classification instead of an SVM classifier. |
| Near-duplicate classification categories | Abstract | Partially represented in API labels | The paper frames the task around near-duplicate detection. |

## 14. Project Adaptation

The current project provides a Django REST Framework API skeleton, persistence models, DOM capture and normalization services, OpenAPI documentation, a structural baseline, and Tree Kernel similarity services.

This section describes engineering adaptation only. It is not a claim about the paper method.

Current implementation adaptation:

- `structural_baseline_v1` is a project baseline and is not part of the paper method.
- `tree_kernel_stk_v1`, `tree_kernel_sstk_v1`, and `tree_kernel_ptk_v1` implement Tree Kernel services in the project.
- `tree_kernel_combined_v1` combines normalized kernel values and feeds threshold classification.
- Direct threshold classification is an engineering decision. The paper reports SVM classification over similarity vectors.

## 15. Provisional Baseline

The structural baseline is provisional. It uses implementation-level features to validate the architecture and tests.

It must not be called a Tree Kernel.

## 16. Proposed Improvement

Pending complete paper analysis.

## 17. Future Work

- Confirm and read the canonical paper source.
- Complete evidence-backed methodology extraction.
- Verify implemented Tree Kernel services against paper-supported definitions.
- Calibrate thresholds with a labelled dataset.
- Implement an SVM classifier workflow if the project aims to reproduce the paper's experimental procedure.

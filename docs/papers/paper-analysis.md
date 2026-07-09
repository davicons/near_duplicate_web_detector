# Paper Analysis

## Paper

Title: `Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference`

Expected source file:

`docs/papers/source/paper-tree-kernels.pdf`

Status: `docs/quality/paper 3.pdf` has been read as the local working source. The canonical project path `docs/papers/source/paper-tree-kernels.pdf` is still missing, so exact-reproduction claims must remain conservative until the source is confirmed there.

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

The paper proposes a TK-based classification approach for pairs of web pages. It represents web pages through DOM trees, applies DOM representation strategies, computes Tree Kernel-based similarity scores, builds a 9-component similarity vector, and feeds that vector into a supervised classifier.

Evidence:

- Source file: [paper 3.pdf](../quality/paper%203.pdf)
- Sections: 3.1, 3.2, 4.2
- Extracted concept: the proposed approach combines DOM representation strategies, three TK functions, 9-component similarity vectors, and SVM classification.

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

The paper reports a freely available massive dataset of about 100k manually annotated web page pairs used for preliminary classification experiments. It describes three dataset parts: SS with approximately 97k pairs from 9 open-source applications, DS with approximately 1k same-website pairs from real-world websites, and TS with approximately 500 additional pairs from the same websites as DS.

Evidence:

- Source file: [paper 3.pdf](../quality/paper%203.pdf)
- Sections: Abstract and 4.1
- Extracted concept: about 100k manually annotated web page pairs were used; SS, DS, and TS are the dataset partitions described by the paper.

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
| 9-component similarity vector | Sections 3.2 and 4.2 | Implemented as project adaptation | `tree_kernel_vector:v2` computes 3 DOM representations x 3 kernel-style similarities. Current kernel implementations and tree limits are engineering decisions. |
| SVM classification workflow | Section 4.2 | Project adaptation implemented and locally trained | `svm_classifier:v3` trains an SVM over persisted 9-component vectors. A local artifact exists, but exact reproduction of the paper workflow remains pending until the confirmed source, original DOM snapshots, and dataset procedure are reconciled. |
| Near-duplicate classification categories | Abstract | Partially represented in API labels | The paper frames the task around near-duplicate detection. |

## 14. Project Adaptation

The current project provides a Django REST Framework API skeleton, persistence models, DOM capture and normalization services, OpenAPI documentation, a structural baseline, and Tree Kernel similarity services.

This section describes engineering adaptation only. It is not a claim about the paper method.

Current implementation adaptation:

- `structural_baseline_v1` is a project baseline and is not part of the paper method.
- `tree_kernel_stk_v1`, `tree_kernel_sstk_v1`, and `tree_kernel_ptk_v1` implement Tree Kernel services in the project.
- `tree_kernel_combined_v1` combines normalized kernel values and feeds threshold classification.
- `tree_kernel_vector:v2` generates a 9-component vector and includes tree-size execution safeguards that are not paper parameters.
- `svm_classifier:v3` trains an SVM over `tree_kernel_vector:v2` features stored in PostgreSQL.
- `hydrate_dataset_pair_html` can download live HTML from state URLs when the imported dataset lacks original DOM snapshots. This is an implementation adaptation only.
- Direct threshold classification is an engineering decision. The paper reports SVM classification over similarity vectors, and the current SVM workflow is a project adaptation until fully reconciled with the source paper.

## 15. Provisional Baseline

The structural baseline is provisional. It uses implementation-level features to validate the architecture and tests.

It must not be called a Tree Kernel.

## 16. Current Local Training Evidence

The current workspace includes an operational `svm_classifier:v3` artifact trained from the local `DS.db` after live URL hydration.

Project-local evidence:

- Imported DS labelled pairs: `965`.
- Hydrated DS pairs: `61`.
- Persisted feature vectors: `61`.
- Model artifact: `artifacts/models/svm_classifier_v3.joblib`.
- Evaluation report: `data/ml/reports/svm_evaluation_ds.json`.
- Training split metrics: `accuracy = 0.5385`, `macro_f1 = 0.3988`.
- DS feature-set evaluation metrics: `accuracy = 0.5574`, `macro_f1 = 0.4165`.

These are project-local results and are not comparable to Table 3 as paper reproduction evidence.

## 17. Proposed Improvement

Obtain original crawled DOM snapshots or use the replication package data needed to compute vectors under the same conditions as the paper. Then evaluate the project SVM workflow on DS, SS, and TS and compare only evidence-backed results.

## 18. Future Work

- Confirm and read the canonical paper source.
- Complete evidence-backed methodology extraction.
- Verify implemented Tree Kernel services against paper-supported definitions.
- Calibrate thresholds with a labelled dataset.
- Reconcile `svm_classifier:v3` with the paper's exact experimental procedure and dataset setup.
- Replace live URL hydration with original DOM snapshot ingestion if those snapshots become available.

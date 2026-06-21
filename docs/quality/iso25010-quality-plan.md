# ISO/IEC 25010:2023 Quality Plan

This plan evaluates the current academic iteration of the near-duplicate web detector. The implementation is based on the paper "Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference" and currently includes both a structural baseline and Tree Kernel similarity services.

Project objective: implement and evaluate a Tree Kernel-based method to detect redundant web states and reduce unnecessary automated E2E tests. The structural baseline remains available as an intermediate comparator used to validate the API, persistence, normalization, and measurement workflow.

Methodology note: the current API classifies direct similarity scores with thresholds. The paper reports Tree Kernel similarity vectors used with an SVM classifier. Threshold-based classification is therefore evaluated here as a project implementation decision, not as a paper-reported experimental method.

The indicators and formulae in this document are ISO/IEC 25010-oriented software quality indicators for this implementation. They are not presented as formulas, parameters, results, or experimental metrics from the paper unless explicitly stated with paper evidence.

## 1. Functional Suitability

Objective: verify that the API captures, normalizes, compares, classifies, and persists web states according to the defined scope.

Indicators:

- Endpoint coverage = implemented endpoints / required endpoints.
- Classification scenario coverage = passed classification scenarios / required classification scenarios.
- Persistence success rate = persisted valid operations / executed valid operations.

Implementation quality formulae:

- Endpoint coverage = 5 / 5.
- Classification scenario coverage = passed tests for clone, near_duplicate, distinct / 3.
- Persistence success rate = successful state and comparison persistence tests / persistence tests executed.

Tests:

- DOM identical -> clone.
- Same template with different text -> near_duplicate.
- Different structures -> distinct.
- State persistence.
- Comparison persistence.

Evidence:

- `tests/test_similarity.py`
- `tests/test_api.py`
- `pytest.ini`

## 2. Performance Efficiency

Objective: measure processing cost for capture, DOM normalization, similarity feature extraction, Tree Kernel computation, and comparison.

Indicators:

- Capture load time in milliseconds.
- Normalization time in milliseconds.
- Structural baseline comparison time in milliseconds.
- Tree Kernel comparison time in milliseconds.
- Average comparison throughput = comparisons completed / elapsed seconds.

Implementation quality formulae:

- Capture load time = browser capture end timestamp - capture start timestamp.
- Average comparison time = sum(comparison durations) / number of comparisons.

Tests:

- Unit-level timing around normalization, structural comparison, and Tree Kernel comparison.
- Integration-level timing from URL capture metadata.

Evidence:

- `WebState.load_time_ms`
- Future benchmark report under `docs/quality/`

Current limitations:

- This iteration stores capture load time but does not yet include automated performance benchmarks.
- Tree Kernel runtime benchmarks are not yet automated.
- Thresholds are not calibrated with a labelled dataset.

## 3. Reliability

Objective: ensure controlled behavior for malformed input, rejected URLs, inaccessible pages, and reproducible normalization.

Indicators:

- Controlled error rate = controlled failures / total expected failure cases.
- Normalization reproducibility = identical normalized output count / repeated normalization runs.

Implementation quality formulae:

- Controlled error rate = invalid URL, private URL, inaccessible page handled with expected status / 3.
- Normalization reproducibility = repeated equal outputs / repeated runs.

Tests:

- Invalid URL -> 400.
- Private URL -> rejected.
- Inaccessible page -> controlled error.
- Normalization reproducible.

Evidence:

- `tests/test_api.py`
- `tests/test_dom_normalizer.py`

## 4. Maintainability

Objective: preserve separation of concerns and make algorithm replacement traceable.

Indicators:

- API-business separation = views without DOM/capture/similarity algorithm internals.
- Service modularity = independent modules for crawler, DOM, similarity, and classification.
- Algorithm traceability = persisted `algorithm`, `metrics`, and `thresholds` per comparison.

Tests:

- Code review checklist.
- Verification of service package boundaries.
- Persistence tests validating comparison metadata.

Evidence:

- `services/crawler/`
- `services/dom/`
- `services/similarity/`
- `services/classification/`
- `apps/comparisons/models.py`

## 5. Security

Objective: reduce SSRF and data exposure risks in the capture endpoint.

Indicators:

- URL scheme rejection = rejected non-HTTP(S) URLs / tested non-HTTP(S) URLs.
- Private target rejection = rejected private/local targets / tested private/local targets.
- Secret storage violations = secrets committed / expected secrets committed.

Implementation quality formulae:

- URL scheme rejection rate = rejected invalid schemes / invalid scheme tests.
- Private target rejection rate = rejected private targets / private target tests.
- Secret storage violations = 0 required.

Tests:

- URL invalid -> 400.
- Local/private URL -> rejected.
- Manual review of `.env.example`, settings, and repository files.

Evidence:

- `services/crawler/security.py`
- `.env.example`
- `.gitignore`
- `tests/test_api.py`

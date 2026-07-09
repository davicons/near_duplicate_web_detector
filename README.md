# Near Duplicate Web Detector

Academic prototype based on the paper **"Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference"** by Corazza, Di Martino, Peron, and Starace.

This iteration implements a Django REST Framework API for capturing, normalizing, comparing, and classifying web states. The current comparison API defaults to the provisional structural baseline, the detector API exposes the phase 2 Tree Kernel similarity-vector generator, and `svm_classifier:v3` adds supervised classification over persisted vectors.

## Project Objective

Develop a Django REST Framework API that captures the DOM of web pages, normalizes it, represents it as a tree, compares two web states, and classifies them as `clone`, `near_duplicate`, or `distinct`.

The academic objective is to implement a Tree Kernel-based method for detecting redundant web states during automated model inference, with the purpose of reducing unnecessary automated E2E tests.

Current implementation status: the active default comparison method is the structural baseline available as `structural_baseline_v1`. The phase 2 vector generator is available as `tree_kernel_vector:v2`. The phase 3 classifier is available as `svm_classifier:v3`; a local model artifact has been trained from hydrated DS pairs and saved at `artifacts/models/svm_classifier_v3.joblib`.

## Scope

- Capture web states from public HTTP/HTTPS URLs with Playwright.
- Normalize HTML while preserving DOM parent-child structure.
- Compare stored or captured states using the structural baseline.
- Classify results as `clone`, `near_duplicate`, or `distinct`.
- Persist captured states and comparisons.

## API

- `POST /api/v1/states/capture/`
- `POST /api/v1/states/compare/`
- `POST /api/v1/urls/compare/`
- `POST /api/detector/tree-kernel-vector/`
- `POST /api/detector/svm-predict/`
- `GET /api/v1/states/`
- `GET /api/v1/comparisons/`
- `GET /` redirects to `/api/docs/`
- `GET /api/schema/`
- `GET /api/docs/`

## Setup

```powershell
pip install -r requirements.txt
python -m playwright install chromium
python manage.py migrate
python -m pytest
python manage.py runserver
```

The mandatory runtime stack is Python, Django, Django REST Framework, PostgreSQL, Playwright, BeautifulSoup, lxml, scikit-learn, pandas, numpy, joblib, pytest, pytest-django, and drf-spectacular for OpenAPI. PostgreSQL is the main runtime database. Tests use SQLite only to keep the local verification suite isolated from an external database service.

Runtime configuration is read from environment variables. Use `.env.example` as the template for local `.env` values, and do not commit real secrets.

Docker and Docker Compose are planned for a later infrastructure phase. They are intentionally not included in this iteration.

The required initial academic workflow is documented in `docs/initial-workflow.md`.

The separation between original paper method, project adaptation, provisional baseline, proposed improvement, and future work is documented in `docs/methodology-traceability.md`.

Scientific documentation for this iteration is maintained in `docs/scientific-documentation.md`.

## structural_baseline:v1

The structural baseline is available as `structural_baseline_v1`. It combines:

- tag frequency similarity;
- node-count similarity;
- maximum-depth similarity;
- parent-child relation similarity;
- tag-sequence similarity.

Default provisional thresholds:

- `similarity >= 0.95`: `clone`
- `similarity >= 0.75 and < 0.95`: `near_duplicate`
- `similarity < 0.75`: `distinct`

These thresholds must be calibrated with a labelled dataset.

Command-line usage:

```powershell
python manage.py compare_pages data/samples/page_a.html data/samples/page_c_near_duplicate.html --mode structural_baseline
```

## tree_kernel_vector:v2

`tree_kernel_vector:v2` is the second implementation phase. It is inspired by Corazza et al. (2021), where web pages are represented through DOM trees and compared with Tree Kernel functions.

This phase generates a 9-component similarity vector from:

- three DOM representations: `as_is`, `only_body`, and `only_body_no_scripts`;
- three kernel-style similarities: `subtree_kernel`, `subset_tree_kernel`, and `partial_tree_kernel`.

Output shape:

```json
{
  "version": "tree_kernel_vector:v2",
  "similarity_vector": {
    "as_is_subtree_kernel": 0.0,
    "as_is_subset_tree_kernel": 0.0,
    "as_is_partial_tree_kernel": 0.0,
    "only_body_subtree_kernel": 0.0,
    "only_body_subset_tree_kernel": 0.0,
    "only_body_partial_tree_kernel": 0.0,
    "only_body_no_scripts_subtree_kernel": 0.0,
    "only_body_no_scripts_subset_tree_kernel": 0.0,
    "only_body_no_scripts_partial_tree_kernel": 0.0
  },
  "implementation_limits": {
    "max_tree_nodes": 400,
    "max_tree_depth": 8,
    "max_children_per_node": 8,
    "note": "Engineering safeguards for local execution; not paper parameters."
  }
}
```

The current kernel functions are initial functional approximations used to produce normalized values between `0` and `1`. They are implementation decisions and should not be reported as an exact reproduction of the paper formulas. The tree-size limits are engineering safeguards for local execution and are not paper parameters.

Command-line usage:

```powershell
python manage.py compare_pages data/samples/page_a.html data/samples/page_c_near_duplicate.html --mode tree_kernel_vector
```

Endpoint:

```text
POST /api/detector/tree-kernel-vector/
```

Request example:

```json
{
  "html_a": "<html><body><main><h1>A</h1></main></body></html>",
  "html_b": "<html><body><main><h1>B</h1></main></body></html>"
}
```

## PostgreSQL + svm_classifier:v3

`svm_classifier:v3` is the supervised classification phase. It imports labelled Near-Duplicate Study DataSet pairs into PostgreSQL, persists `tree_kernel_vector:v2` features, trains an SVM, stores the model artifact, records metrics, and exposes prediction through the detector API.

Database roles:

- PostgreSQL is the principal project database.
- `DS.db`, `SS.db`, and `TS.db` are external source files only.
- External `.db` files are read with `sqlite3` in read-only mode and are never used as the main system database.
- Imported pairs are stored in `WebPagePair`.
- The inspected dataset stores `state1` and `state2` references, not raw HTML. Imported pairs can therefore be created with pending HTML.
- HTML/DOM for a labelled pair can be uploaded later through `POST /api/detector/dataset-pairs/upload-html/`.
- Generated 9-component vectors are stored in `KernelFeatureVector`.
- Training and evaluation metadata are stored in `SVMModelRun`.

Expected external dataset location:

```text
data/near_duplicate_dataset/DS.db
data/near_duplicate_dataset/SS.db
data/near_duplicate_dataset/TS.db
```

If those files are missing, place them in `data/near_duplicate_dataset/` before running import commands.

Recommended flow:

```powershell
python manage.py inspect_external_dataset data/near_duplicate_dataset/DS.db
python manage.py import_near_duplicate_dataset data/near_duplicate_dataset/DS.db --source DS --limit 1000
python manage.py import_near_duplicate_dataset data/near_duplicate_dataset/SS.db --source SS --limit 5000
python manage.py import_near_duplicate_dataset data/near_duplicate_dataset/TS.db --source TS --limit 500
```

After import, upload HTML for each labelled pair before feature generation:

```text
POST /api/detector/dataset-pairs/upload-html/
```

Upload by pair id:

```json
{
  "pair_id": 1,
  "html_a": "<html><body><main><h1>A</h1></main></body></html>",
  "html_b": "<html><body><main><h1>B</h1></main></body></html>"
}
```

Or upload by dataset reference:

```json
{
  "source": "SS",
  "external_id": "addressbook|crawl-addressbook-60min|index|state3",
  "html_a": "<html>...</html>",
  "html_b": "<html>...</html>"
}
```

If the imported dataset metadata contains state URLs, HTML can be hydrated from the current live URLs as an engineering-only fallback:

```powershell
python manage.py hydrate_dataset_pair_html --source DS --limit 120 --timeout 5
```

This live URL hydration is not part of the paper methodology and does not recover the original crawled DOM snapshots from the dataset.

Then build features and train/evaluate:

```powershell
python manage.py build_kernel_features --source DS --limit 1000
python manage.py build_kernel_features --source SS --limit 5000
python manage.py build_kernel_features --source TS --limit 500
python manage.py train_svm_classifier --source DS --limit 1000
python manage.py evaluate_svm_classifier --source SS --report data/ml/reports/svm_evaluation_ss.json
python manage.py evaluate_svm_classifier --source TS --report data/ml/reports/svm_evaluation_ts.json
python manage.py predict_pair_with_svm data/samples/page_a.html data/samples/page_c_near_duplicate.html
```

Optional CSV export while building features:

```powershell
python manage.py build_kernel_features --source DS --limit 1000 --output-csv data/ml/features/ds_features.csv
```

The trained artifact is saved by default at:

```text
artifacts/models/svm_classifier_v3.joblib
```

Prediction endpoint:

```text
POST /api/detector/svm-predict/
```

Request example:

```json
{
  "html_a": "<html><body><main><h1>A</h1></main></body></html>",
  "html_b": "<html><body><main><h1>B</h1></main></body></html>"
}
```

Response shape:

```json
{
  "version": "svm_classifier:v3",
  "feature_generator": "tree_kernel_vector:v2",
  "prediction": "near_duplicate",
  "probabilities": {
    "clone": 0.12,
    "near_duplicate": 0.81,
    "distinct": 0.07
  },
  "similarity_vector": {
    "as_is_subtree_kernel": 0.0,
    "as_is_subset_tree_kernel": 0.0,
    "as_is_partial_tree_kernel": 0.0,
    "only_body_subtree_kernel": 0.0,
    "only_body_subset_tree_kernel": 0.0,
    "only_body_partial_tree_kernel": 0.0,
    "only_body_no_scripts_subtree_kernel": 0.0,
    "only_body_no_scripts_subset_tree_kernel": 0.0,
    "only_body_no_scripts_partial_tree_kernel": 0.0
  }
}
```

If no trained model exists, the API returns `503` with:

```json
{
  "error": "SVM model artifact not found. Train the model first."
}
```

### Current local SVM run

The current workspace contains a trained `svm_classifier:v3` artifact generated from the available DS database after live URL hydration.

Executed flow:

```powershell
python manage.py import_near_duplicate_dataset data/near_duplicate_dataset/DS.db --source DS
python manage.py hydrate_dataset_pair_html --source DS --limit 120 --timeout 5
python manage.py build_kernel_features --source DS --batch-size 1
python manage.py train_svm_classifier --source DS --no-grid-search
python manage.py evaluate_svm_classifier --source DS --report data/ml/reports/svm_evaluation_ds.json
```

Local run summary:

- Imported DS labelled pairs: `965`.
- Hydrated DS pairs with HTML from live URLs: `61`.
- Generated `tree_kernel_vector:v2` feature rows: `61`.
- Trained artifact: `artifacts/models/svm_classifier_v3.joblib`.
- Active model run: `SVMModelRun.id = 1`.
- Training label distribution: `clone = 25`, `near_duplicate = 15`, `distinct = 21`.
- Training split metrics: `accuracy = 0.5385`, `macro_f1 = 0.3988`.
- DS feature-set evaluation report: `data/ml/reports/svm_evaluation_ds.json`, with `accuracy = 0.5574` and `macro_f1 = 0.4165`.

This model is operational for API/CLI prediction, but it is not a faithful reproduction of the paper results because the included `.db` files do not contain the original crawled DOM snapshots.

## Demo local de paginas near-duplicate

Las paginas locales de demostracion estan en `demo_pages/` y permiten probar los casos `clone`, `near_duplicate` y `distinct` con el baseline estructural.

Para capturar URLs locales, agrega manualmente en `.env` durante desarrollo:

```env
ALLOW_LOCAL_CAPTURE=True
```

Esta opcion esta desactivada por defecto y solo se aplica si `DJANGO_DEBUG=True`.

Levanta el servidor de paginas demo:

```powershell
cd C:\Users\RONALD\Desktop\near_duplicate_web_detector\demo_pages
python -m http.server 9000
```

Levanta Django en otra terminal:

```powershell
cd C:\Users\RONALD\Desktop\near_duplicate_web_detector
python manage.py runserver
```

Abre Swagger:

```text
http://127.0.0.1:8000/api/docs/
```

Endpoint recomendado:

```text
POST /api/v1/urls/compare/
```

Casos esperados:

- `producto_laptop.html` vs `producto_laptop.html`: `clone`.
- `producto_laptop.html` vs `producto_celular.html`: `near_duplicate`.
- `producto_laptop.html` vs `carrito.html`: `distinct`.

Consulta `demo_pages/README.md` para los payloads JSON completos.

## Tree Kernel Methodology Note

The paper describes Tree Kernel similarity vectors used as input features for an SVM classifier. This project separates the phases explicitly: `structural_baseline_v1` is an engineering baseline, `tree_kernel_vector:v2` generates the 9-component vector, and `svm_classifier:v3` trains a supervised classifier over persisted vectors.

The current kernel functions may still be approximations if they have not been reconciled with the exact formulas in the confirmed paper source. Do not report this implementation as an exact reproduction of Corazza et al. until the formulas, dataset procedure, and SVM workflow are validated against the paper. Macro-F1, confusion matrix, and class distribution are recorded for SVM training/evaluation.

## Later Infrastructure Phase

- Add a Dockerfile for the Django API.
- Add Docker Compose services for the API and PostgreSQL.
- Include Playwright browser installation in the container image.
- Document containerized test and migration commands.
- Calibrate thresholds with a labelled dataset.
- Reconcile the current kernel approximations with evidence-backed formulas from the paper.
- Extend SVM evaluation reports on SS and TS after enough HTML/DOM content is available for those imported pairs.

# ============================================================
# DEMO: Near Duplicate Web Detector
# Basado en: Corazza et al. (2021) - Tree Kernels for Web States
# ============================================================
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  NEAR DUPLICATE WEB DETECTOR - DEMO" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# ---- PASO 1: Contexto académico ----
Write-Host "---[ PASO 1: Contexto Academico ]---" -ForegroundColor Yellow
Write-Host "Paper: Web Application Testing: Using Tree Kernels"
Write-Host "       to Detect Near-duplicate States in Automated Model Inference"
Write-Host "Autores: Corazza, Di Martino, Peron, & Starace (2021)"
Write-Host "Problema: Crawling genera estados near-duplicate que inflan"
Write-Host "         el modelo y aumentan pruebas E2E innecesarias."
Write-Host "Solucion del paper: Tree Kernels sobre DOM trees para detectar redundancia."
Write-Host "Demo actual: baseline estructural; TK/SVM son adaptaciones del proyecto."
Write-Host ""

# ---- PASO 2: Tests ----
Write-Host "---[ PASO 2: Ejecutar Tests ]---" -ForegroundColor Yellow
Write-Host ">>> pytest tests/ -v --tb=short"
python -m pytest tests/ -v --tb=short 2>&1
Write-Host ""

# ---- PASO 3: Cobertura ----
Write-Host "---[ PASO 3: Cobertura de codigo ]---" -ForegroundColor Yellow
python -m coverage run -m pytest tests/ -q 2>&1 | Out-Null
python -m coverage report --include="services/*,apps/*" 2>&1
Write-Host ""

# ---- PASO 4: Demo Python Shell (pipeline completo) ----
Write-Host "---[ PASO 4: Pipeline completo en Python ]---" -ForegroundColor Yellow
$env:DJANGO_SETTINGS_MODULE = "config.settings"
python -c @"
import django, os
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
django.setup()

from services.dom.normalizer import DomNormalizer
from services.similarity.structural_baseline import StructuralBaselineSimilarity
from services.classification.thresholds import ThresholdClassifier

n = DomNormalizer()
s = StructuralBaselineSimilarity()
c = ThresholdClassifier()

# Caso 1: Clone (identico)
html_a = '<html><body><main><h1>Clean Code</h1><button>Add</button></main></body></html>'
html_b = '<html><body><main><h1>Clean Code</h1><button>Add</button></main></body></html>'
na = n.normalize(html_a)
nb = n.normalize(html_b)
r = s.compare(na, nb)
print(f'CASO 1 - DOM identico')
print(f'  Similitud: {r.similarity}')
print(f'  Clasificacion: {c.classify(r.similarity)}')
print(f'  Metricas: {r.metrics[\"component_scores\"]}')
print()

# Caso 2: Near-duplicate (misma estructura, diferente texto)
html_c = '<html><body><main><h1>Clean Code</h1><p>Robert Martin</p><button>Add</button></main></body></html>'
html_d = '<html><body><main><h1>Refactoring</h1><p>Martin Fowler</p><button>Add</button></main></body></html>'
nc = n.normalize(html_c)
nd = n.normalize(html_d)
r = s.compare(nc, nd)
print(f'CASO 2 - Misma estructura, texto diferente')
print(f'  Similitud: {r.similarity}')
print(f'  Clasificacion: {c.classify(r.similarity)}')
print(f'  Metricas: {r.metrics[\"component_scores\"]}')
print()

# Caso 3: Distinct (estructura diferente)
html_e = '<html><body><nav><ul><li>A</li><li>B</li></ul></nav><footer>Legal</footer></body></html>'
html_f = '<html><body><main><article><h1>Book</h1><button>Add</button></article></main></body></html>'
ne = n.normalize(html_e)
nf = n.normalize(html_f)
r = s.compare(ne, nf)
print(f'CASO 3 - Estructura diferente')
print(f'  Similitud: {r.similarity}')
print(f'  Clasificacion: {c.classify(r.similarity)}')
print(f'  Metricas: {r.metrics[\"component_scores\"]}')
print()

# Mostrar DOM normalizado
print('--- DOM Normalizado (Caso 2 - state_a) ---')
print(nd[:200] + '...')
print()

# Mostrar pesos del baseline
print('--- Pesos del Baseline Estructural ---')
for name, weight in s.weights.items():
    print(f'  {name}: {weight}')
print(f'  Total: {sum(s.weights.values())}')
"@ 2>&1
Write-Host ""

# ---- PASO 5: Endpoints API ----
Write-Host "---[ PASO 5: Endpoints de la API ]---" -ForegroundColor Yellow
Write-Host "Endpoint | Metodo | Descripcion"
Write-Host "---------|--------|------------"
Write-Host "/api/v1/states/capture/      | POST   | Capturar una URL con Playwright"
Write-Host "/api/v1/states/compare/      | POST   | Comparar 2 estados existentes"
Write-Host "/api/v1/urls/compare/        | POST   | Capturar y comparar 2 URLs"
Write-Host "/api/detector/tree-kernel-vector/ | POST | Generar vector de similitud v2"
Write-Host "/api/detector/svm-predict/   | POST   | Clasificacion SVM del proyecto"
Write-Host "/api/v1/states/              | GET    | Listar estados capturados"
Write-Host "/api/v1/comparisons/         | GET    | Listar comparaciones"
Write-Host "/api/schema/                 | GET    | OpenAPI Schema (JSON)"
Write-Host "/api/docs/                   | GET    | Swagger UI interactivo"
Write-Host ""

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Para iniciar el servidor:" -ForegroundColor Cyan
Write-Host "  python manage.py runserver" -ForegroundColor White
Write-Host "  Luego abre http://localhost:8000/api/docs/" -ForegroundColor White
Write-Host "============================================" -ForegroundColor Cyan

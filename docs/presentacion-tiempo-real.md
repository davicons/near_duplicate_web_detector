# Presentacion en tiempo real

## Objetivo de la presentacion

Mostrar el prototipo `near_duplicate_web_detector` como una adaptacion academica del paper `Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference`, enfocada en detectar estados web redundantes o casi duplicados para reducir pruebas E2E innecesarias.

La demo en vivo debe usar el baseline estructural como mecanismo seguro de demostracion. El baseline no debe llamarse Tree Kernel.

## Mensaje central

El problema es que la exploracion automatizada de aplicaciones web puede generar muchos estados similares. Estos estados aumentan el tamano del modelo y provocan pruebas E2E redundantes. El paper propone representar las paginas como arboles DOM y comparar esos arboles mediante Tree Kernels. Este proyecto implementa una API que captura, normaliza y compara estados web; para la demostracion se usa una linea base estructural, mientras que los servicios Tree Kernel y SVM existentes deben presentarse como adaptaciones del proyecto que aun requieren reconciliacion completa con la metodologia exacta del paper.

## Estructura sugerida, 8 a 10 minutos

1. Problema, 1 minuto

   En pruebas E2E automatizadas, una herramienta puede visitar muchas paginas que cambian en texto, precio, datos o pequenos detalles visuales, pero que representan la misma funcionalidad. Eso produce estados casi duplicados y aumenta pruebas innecesarias.

2. Paper base, 1 minuto

   El paper de Corazza, Di Martino, Peron y Starace propone detectar estados near-duplicate usando representaciones DOM tipo arbol, funciones Tree Kernel y clasificacion supervisada.

3. Metodo del paper, 1 minuto

   La metodologia documentada usa tres variantes de Tree Kernels: STK, SSTK y PTK. Tambien usa tres representaciones DOM para construir un vector de 9 componentes y alimentar un clasificador SVM.

4. Adaptacion del proyecto, 1 minuto

   El proyecto implementa una API con Django REST Framework para capturar paginas, normalizar HTML, representar estructura DOM, comparar estados y clasificar resultados como `clone`, `near_duplicate` o `distinct`.

5. Alcance de la demo, 30 segundos

   La demo en vivo muestra el flujo con `structural_baseline_v1`. Es una linea base provisional basada en estructura DOM, no una implementacion del Tree Kernel del paper.

6. Demo en vivo, 3 a 4 minutos

   Ejecutar tests, mostrar comparaciones `clone`, `near_duplicate` y `distinct`, y explicar las metricas del baseline: frecuencia de etiquetas, cantidad de nodos, profundidad maxima, relaciones padre-hijo y secuencia de etiquetas.

7. Limitaciones, 1 minuto

   Los umbrales del baseline son provisionales. Los servicios Tree Kernel y SVM actuales son adaptaciones de proyecto. Los resultados locales no deben compararse directamente con la tabla del paper porque dependen de HTML hidratado desde URLs vivas y de aproximaciones actuales.

8. Cierre, 30 segundos

   El valor del proyecto es tener una base funcional y trazable para avanzar hacia deteccion de redundancia basada en Tree Kernels y clasificacion supervisada.

## Guion breve

Inicio:

```text
Este proyecto nace de un problema comun en testing automatizado: cuando una herramienta explora una aplicacion web, puede encontrar muchas paginas que son muy parecidas entre si. Si todas se tratan como estados diferentes, el modelo crece y se generan pruebas E2E innecesarias.
```

Paper:

```text
El trabajo base es Web Application Testing: Using Tree Kernels to Detect Near-duplicate States in Automated Model Inference. Su idea principal es representar cada pagina como un arbol DOM y usar funciones Tree Kernel para medir similitud entre estados web.
```

Metodo:

```text
La metodologia documentada combina tres funciones Tree Kernel, STK, SSTK y PTK, con tres representaciones DOM. De esa combinacion se obtiene un vector de 9 componentes que posteriormente se usa en un clasificador SVM para decidir si dos paginas son clone, near_duplicate o distinct.
```

Proyecto:

```text
En este prototipo construimos una API con Django REST Framework. La API puede capturar HTML, normalizarlo, comparar estados y devolver una clasificacion. Para esta presentacion uso el baseline estructural, que es una decision de ingenieria para validar el flujo completo antes de afirmar una reproduccion exacta del paper.
```

Demo:

```text
Voy a mostrar tres casos controlados. Primero, dos paginas identicas deben clasificarse como clone. Segundo, dos paginas con estructura casi igual pero contenido diferente deben caer como near_duplicate. Tercero, dos estructuras funcionalmente distintas deben clasificarse como distinct.
```

Cierre:

```text
La conclusion es que el sistema ya permite demostrar el flujo de captura, normalizacion, comparacion y clasificacion. El siguiente paso academico es consolidar la reproduccion exacta del enfoque Tree Kernel y validar el clasificador con datos comparables al paper.
```

## Demo recomendada por terminal

Ejecutar desde la raiz del proyecto:

```powershell
.\demo_exposicion.ps1
```

Si se quiere mostrar solo una comparacion rapida:

```powershell
python manage.py compare_pages data/samples/page_a.html data/samples/page_c_near_duplicate.html --mode structural_baseline
```

Si se quiere mostrar el vector inspirado en Tree Kernels como adaptacion del proyecto:

```powershell
python manage.py compare_pages data/samples/page_a.html data/samples/page_c_near_duplicate.html --mode tree_kernel_vector
```

Al presentar este ultimo comando, decir explicitamente que `tree_kernel_vector:v2` es una adaptacion funcional del proyecto y no una afirmacion de reproduccion exacta del paper.

## Demo opcional con Swagger

1. Levantar Django:

```powershell
python manage.py runserver
```

2. Abrir:

```text
http://127.0.0.1:8000/api/docs/
```

3. Usar el endpoint:

```text
POST /api/v1/urls/compare/
```

4. Para paginas locales de demo, habilitar solo en desarrollo:

```env
ALLOW_LOCAL_CAPTURE=True
```

5. En otra terminal, levantar las paginas:

```powershell
python -m http.server 9000
```

Directorio de ejecucion para ese servidor:

```text
demo_pages/
```

URLs:

```text
http://127.0.0.1:9000/producto_laptop.html
http://127.0.0.1:9000/producto_celular.html
http://127.0.0.1:9000/carrito.html
```

## Ejemplos con paginas web reales

Estos ejemplos usan sitios publicos de demostracion pensados para scraping y pruebas automatizadas. Son mas estables que tiendas reales, periodicos o redes sociales, que pueden bloquear Playwright, cambiar contenido dinamicamente o exigir cookies.

Endpoint:

```text
POST /api/v1/urls/compare/
```

Caso real 1: `clone`

```json
{
  "url_a": "https://books.toscrape.com/catalogue/page-1.html",
  "url_b": "https://books.toscrape.com/catalogue/page-1.html"
}
```

Explicacion para la exposicion:

```text
Este caso compara la misma pagina contra si misma. Sirve como control positivo: la estructura DOM normalizada deberia coincidir y clasificarse como clone.
```

Caso real 2: `near_duplicate`

```json
{
  "url_a": "https://books.toscrape.com/catalogue/page-1.html",
  "url_b": "https://books.toscrape.com/catalogue/page-2.html"
}
```

Explicacion para la exposicion:

```text
Estas dos paginas muestran productos distintos, pero usan la misma plantilla de catalogo. Cambian textos, precios e imagenes, pero la estructura de la pagina se mantiene muy parecida. Este es el ejemplo mas claro de near_duplicate.
```

Caso real 3: `near_duplicate`

```json
{
  "url_a": "https://quotes.toscrape.com/page/1/",
  "url_b": "https://quotes.toscrape.com/page/2/"
}
```

Explicacion para la exposicion:

```text
Ambas paginas muestran listas de citas con la misma estructura general. El contenido cambia, pero la plantilla es casi igual. Es util para mostrar que el sistema no compara solo texto, sino estructura.
```

Caso real 4: `distinct`

```json
{
  "url_a": "https://books.toscrape.com/catalogue/page-1.html",
  "url_b": "https://quotes.toscrape.com/page/1/"
}
```

Explicacion para la exposicion:

```text
Aunque ambos sitios son publicos y simples, cumplen funciones diferentes: uno lista productos y el otro lista citas. La estructura DOM cambia lo suficiente para clasificarse como distinct.
```

Caso real 5: `distinct`

```json
{
  "url_a": "https://example.com",
  "url_b": "https://books.toscrape.com/catalogue/page-1.html"
}
```

Explicacion para la exposicion:

```text
Este caso compara una pagina minima contra un catalogo completo. Sirve como control negativo porque las estructuras son claramente diferentes.
```

Resultados preliminares obtenidos con HTML publico y `structural_baseline_v1`:

| Caso | Similitud preliminar | Clasificacion preliminar |
| --- | ---: | --- |
| `books` pagina 1 contra pagina 1 | `1.0` | `clone` |
| `books` pagina 1 contra pagina 2 | `0.94` | `near_duplicate` |
| `quotes` pagina 1 contra pagina 2 | `0.915692` | `near_duplicate` |
| `books` pagina 1 contra `quotes` pagina 1 | `0.322663` | `distinct` |
| `example.com` contra `books` pagina 1 | `0.085757` | `distinct` |

Estos valores son evidencia de demo del baseline estructural. No son resultados del paper ni resultados Tree Kernel.

## Casos para explicar

| Caso | Entrada | Resultado esperado | Explicacion |
| --- | --- | --- | --- |
| Clone | `producto_laptop.html` contra si misma | `clone` | El DOM normalizado coincide. |
| Near-duplicate | `producto_laptop.html` contra `producto_celular.html` | `near_duplicate` | Cambia el contenido, pero la estructura es muy similar. |
| Distinct | `producto_laptop.html` contra `carrito.html` | `distinct` | La estructura y la funcion de pagina son diferentes. |

## Frases que conviene evitar

```text
Este baseline es un Tree Kernel.
```

Usar en su lugar:

```text
Este baseline es una linea base estructural provisional.
```

```text
Ya reprodujimos exactamente los resultados del paper.
```

Usar en su lugar:

```text
El proyecto implementa una adaptacion funcional. La reproduccion exacta requiere reconciliar formulas, datos originales y condiciones experimentales del paper.
```

```text
Los umbrales actuales son los del paper.
```

Usar en su lugar:

```text
Los umbrales actuales son decisiones de implementacion y deben calibrarse con datos etiquetados.
```

## Preguntas probables

Pregunta: Por que usar DOM y no solo texto?

Respuesta: Porque el objetivo es detectar similitud entre estados web. Dos paginas pueden cambiar textos o valores, pero mantener la misma estructura funcional. El DOM permite capturar esa estructura.

Pregunta: Que diferencia hay entre clone y near_duplicate?

Respuesta: `clone` implica que no hay diferencia perceptible, semantica o funcional. `near_duplicate` permite diferencias visibles, pero mantiene la misma funcionalidad general.

Pregunta: Ya esta implementado el metodo final del paper?

Respuesta: El proyecto ya tiene componentes inspirados en el flujo del paper, como vector de 9 componentes y SVM, pero deben presentarse como adaptaciones del proyecto. La demo principal usa el baseline estructural para evitar afirmar una reproduccion exacta no validada.

Pregunta: Cual es el aporte del prototipo?

Respuesta: Integra captura, normalizacion, comparacion, clasificacion, API y documentacion trazable. Sirve como base funcional para evolucionar hacia una validacion completa del enfoque Tree Kernel.

## Cierre recomendado

```text
En resumen, el proyecto aborda redundancia en pruebas E2E mediante comparacion de estados web. El paper marca el objetivo academico con Tree Kernels y SVM. El prototipo actual demuestra el flujo completo con una baseline estructural y mantiene trazabilidad para avanzar hacia una implementacion y evaluacion mas rigurosa.
```

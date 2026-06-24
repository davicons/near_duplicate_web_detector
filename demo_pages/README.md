# Paginas demo locales

Estas paginas HTML sirven para demostrar el funcionamiento del prototipo `near_duplicate_web_detector` con capturas locales controladas. Estan disenadas para comparar estructuras DOM simples sin usar frameworks externos, imagenes remotas ni servicios de terceros.

## Casos representados

- `clone`: la misma URL se compara contra si misma. El DOM normalizado debe coincidir.
- `near_duplicate`: `producto_laptop.html` y `producto_celular.html` cambian datos de producto, textos y precio, pero conservan casi la misma estructura DOM.
- `distinct`: `carrito.html` usa una estructura funcional distinta basada en tabla y resumen de compra.

## Seguridad para captura local

El proyecto bloquea URLs locales por defecto como proteccion SSRF. Para usar estas paginas en desarrollo, agrega manualmente en tu `.env` local:

```env
ALLOW_LOCAL_CAPTURE=True
```

Esta opcion solo habilita captura local cuando `DJANGO_DEBUG=True`. En produccion debe permanecer desactivada y el valor por defecto documentado es `ALLOW_LOCAL_CAPTURE=False`.

## Levantar servidor de paginas demo

```powershell
cd C:\Users\RONALD\Desktop\near_duplicate_web_detector\demo_pages
python -m http.server 9000
```

URLs locales generadas:

```text
http://127.0.0.1:9000/producto_laptop.html
http://127.0.0.1:9000/producto_celular.html
http://127.0.0.1:9000/carrito.html
```

Django debe ejecutarse en otra terminal:

```powershell
cd C:\Users\RONALD\Desktop\near_duplicate_web_detector
python manage.py runserver
```

Swagger:

```text
http://127.0.0.1:8000/api/docs/
```

Endpoint recomendado:

```text
POST /api/v1/urls/compare/
```

## Casos de prueba manual

Caso 1: `clone`

```json
{
  "url_a": "http://127.0.0.1:9000/producto_laptop.html",
  "url_b": "http://127.0.0.1:9000/producto_laptop.html"
}
```

Resultado esperado:

```text
clone
```

Caso 2: `near_duplicate`

```json
{
  "url_a": "http://127.0.0.1:9000/producto_laptop.html",
  "url_b": "http://127.0.0.1:9000/producto_celular.html"
}
```

Resultado esperado:

```text
near_duplicate
```

Caso 3: `distinct`

```json
{
  "url_a": "http://127.0.0.1:9000/producto_laptop.html",
  "url_b": "http://127.0.0.1:9000/carrito.html"
}
```

Resultado esperado:

```text
distinct
```

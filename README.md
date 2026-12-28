# API REST de una tienda

API con FastAPI sobre una base de datos (SQLite para empezar, Postgres después), con el
dominio de una tienda: **productos, clientes y pedidos**. Proyecto 4 de Neuronode.

Proyecto en construcción.

## Preparar el entorno

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
```

## Arrancar

Escribe una clave en `API_KEY` dentro de `.env` y ejecuta:

```
python -m uvicorn app.main:app
```

La documentación está en http://127.0.0.1:8000/docs. Las rutas de productos, clientes y
pedidos exigen la cabecera `X-API-Key` (en `/docs`, botón **Authorize**).

Datos de ejemplo, con la API en marcha: `python -m scripts.load_demo`

## Probar

```
python -m pytest
```

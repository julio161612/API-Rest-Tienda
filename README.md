# API REST de una tienda

API de **productos, clientes y pedidos** hecha con FastAPI y SQLAlchemy sobre SQLite o
PostgreSQL, con autenticación por API key y tests. Proyecto 4 de Neuronode.

## Qué hace

- Crear, listar, ver, sustituir y borrar productos y clientes.
- Crear, listar, ver y anular pedidos.
- Controla el stock: un pedido se guarda entero o no se guarda, y anularlo devuelve las unidades.
- Conserva en cada línea el precio del momento de la compra.
- Protege las rutas con una API key.

**Tecnología:** FastAPI, Pydantic 2, SQLAlchemy 2, psycopg 3, pytest.

## Organización

```
app/
  main.py        punto de entrada y registro de rutas
  config.py      configuración (variables de entorno o .env)
  database.py    conexión y sesión por petición
  models.py      tablas
  schemas.py     validación de entradas y respuestas
  security.py    comprobación de la API key
  routers/       endpoints de productos, clientes y pedidos
scripts/         carga de datos de ejemplo
tests/           pruebas automáticas
```

## Modelo de datos

```mermaid
erDiagram
    customers ||--o{ orders : hace
    orders ||--o{ order_items : contiene
    products ||--o{ order_items : aparece_en

    customers {
        int id PK
        string name
        string email UK
    }
    products {
        int id PK
        string name
        decimal price
        int stock
    }
    orders {
        int id PK
        int customer_id FK
        datetime created_at
    }
    order_items {
        int id PK
        int order_id FK
        int product_id FK
        int quantity
        decimal unit_price
    }
```

## Puesta en marcha (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
```

Escribe en `.env` una clave larga en `API_KEY` y arranca:

```
python -m uvicorn app.main:app
```

La documentación interactiva (OpenAPI) está en http://127.0.0.1:8000/docs. Pulsa
**Authorize** y escribe tu clave.

Datos de ejemplo de una tienda de café, con la API en marcha y desde otra terminal:

```
python -m scripts.load_demo
```

## Endpoints

Todos exigen la cabecera `X-API-Key`.

| Recurso | Rutas |
|---|---|
| Productos | `GET`, `POST /products` · `GET`, `PUT`, `DELETE /products/{id}` |
| Clientes | `GET`, `POST /customers` · `GET`, `PUT`, `DELETE /customers/{id}` |
| Pedidos | `GET`, `POST /orders` · `GET`, `DELETE /orders/{id}` |

Ejemplo de `POST /orders`:

```json
{"customer_id": 1, "items": [{"product_id": 1, "quantity": 2}]}
```

| Código | Cuándo |
|---|---|
| 401 | Falta la clave o es incorrecta |
| 404 | El recurso no existe |
| 409 | Sin stock, email repetido o borrado de algo que tiene pedidos |
| 422 | Datos no válidos |
| 503 | La API no tiene ninguna clave configurada |

## Usar PostgreSQL

Cambia `DATABASE_URL` en `.env`; no hay que tocar el código:

```
DATABASE_URL=postgresql+psycopg://usuario:clave@servidor/base?sslmode=require
```

Las tablas se crean al arrancar. Probado a mano contra PostgreSQL 18 en Neon, incluidas
10 compras simultáneas de la última unidad: se aceptó una y se rechazaron nueve.

## Tests

```
python -m pytest
python -m pytest --cov=app --cov=scripts
```

Son 25 pruebas, con un 96 % de cobertura. Usan una base SQLite temporal y una clave de
prueba, así que no tocan tus datos.

## Decisiones

- **Stock con un `UPDATE` condicional**, para que dos compras no se lleven la misma unidad.
- **`Numeric` para el dinero**, no `float`.
- **Reglas también en la base de datos** (claves foráneas, email único, sin negativos).
- **API cerrada por defecto:** sin clave configurada no atiende las rutas protegidas.

## Límites conocidos

- Una sola API key, sin usuarios ni permisos.
- Los listados no tienen paginación.
- No hay migraciones (Alembic): solo se crean las tablas que faltan.
- Los tests automáticos no se ejecutan contra PostgreSQL.
- La fecha de los pedidos no indica zona horaria.

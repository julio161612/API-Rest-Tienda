"""Punto de entrada de la API."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI

from app.database import Base, engine
from app.routers import customers, orders, products
from app.security import require_api_key


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Crea las tablas que falten al arrancar."""
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="API de la tienda", lifespan=lifespan)
for module in (products, customers, orders):
    app.include_router(module.router, dependencies=[Depends(require_api_key)])

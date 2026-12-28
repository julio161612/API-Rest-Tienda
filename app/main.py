"""Punto de entrada de la API."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routers import customers, orders, products


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Crea las tablas que falten al arrancar."""
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="API de la tienda", lifespan=lifespan)
app.include_router(products.router)
app.include_router(customers.router)
app.include_router(orders.router)

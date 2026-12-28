"""Endpoints de productos."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product
from app.schemas import ProductCreate, ProductRead

router = APIRouter(prefix="/products", tags=["products"])
DbSession = Annotated[Session, Depends(get_db)]


def get_product_or_404(product_id: int, db: DbSession) -> Product:
    """Busca un producto y responde 404 si no existe."""
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "Producto no encontrado")
    return product


FoundProduct = Annotated[Product, Depends(get_product_or_404)]


@router.post("", response_model=ProductRead, status_code=201)
def create_product(data: ProductCreate, db: DbSession):
    """Crea un producto."""
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    return product


@router.get("", response_model=list[ProductRead])
def list_products(db: DbSession):
    """Lista todos los productos."""
    return db.scalars(select(Product).order_by(Product.id)).all()


@router.get("/{product_id}", response_model=ProductRead)
def read_product(product: FoundProduct):
    """Devuelve un producto."""
    return product


@router.put("/{product_id}", response_model=ProductRead)
def replace_product(data: ProductCreate, product: FoundProduct, db: DbSession):
    """Sustituye todos los datos de un producto."""
    for field, value in data.model_dump().items():
        setattr(product, field, value)
    db.commit()
    return product


@router.delete("/{product_id}", status_code=204)
def delete_product(product: FoundProduct, db: DbSession):
    """Borra un producto que no aparezca en ningún pedido."""
    db.delete(product)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "El producto aparece en pedidos")

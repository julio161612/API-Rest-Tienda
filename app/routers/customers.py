"""Endpoints de clientes."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Customer
from app.schemas import CustomerCreate, CustomerRead

router = APIRouter(prefix="/customers", tags=["customers"])
DbSession = Annotated[Session, Depends(get_db)]


def get_customer_or_404(customer_id: int, db: DbSession) -> Customer:
    """Busca un cliente y responde 404 si no existe."""
    customer = db.get(Customer, customer_id)
    if customer is None:
        raise HTTPException(404, "Cliente no encontrado")
    return customer


FoundCustomer = Annotated[Customer, Depends(get_customer_or_404)]


def save_or_409(db: Session, message: str) -> None:
    """Guarda los cambios; si chocan con una regla de la base de datos, responde 409."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, message)


@router.post("", response_model=CustomerRead, status_code=201)
def create_customer(data: CustomerCreate, db: DbSession):
    """Crea un cliente."""
    customer = Customer(**data.model_dump())
    db.add(customer)
    save_or_409(db, "Ya existe un cliente con ese email")
    return customer


@router.get("", response_model=list[CustomerRead])
def list_customers(db: DbSession):
    """Lista todos los clientes."""
    return db.scalars(select(Customer).order_by(Customer.id)).all()


@router.get("/{customer_id}", response_model=CustomerRead)
def read_customer(customer: FoundCustomer):
    """Devuelve un cliente."""
    return customer


@router.put("/{customer_id}", response_model=CustomerRead)
def replace_customer(data: CustomerCreate, customer: FoundCustomer, db: DbSession):
    """Sustituye todos los datos de un cliente."""
    for field, value in data.model_dump().items():
        setattr(customer, field, value)
    save_or_409(db, "Ya existe un cliente con ese email")
    return customer


@router.delete("/{customer_id}", status_code=204)
def delete_customer(customer: FoundCustomer, db: DbSession):
    """Borra un cliente que no tenga pedidos."""
    db.delete(customer)
    save_or_409(db, "El cliente tiene pedidos")

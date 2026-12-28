"""Forma de los datos que entran y salen de la API."""

from datetime import datetime
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    computed_field,
    field_validator,
)


class ProductCreate(BaseModel):
    """Datos para crear o sustituir un producto."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    stock: int = Field(default=0, ge=0)


class ProductRead(ProductCreate):
    """Producto tal como lo devuelve la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int


class CustomerCreate(BaseModel):
    """Datos para crear o sustituir un cliente."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        """Guarda el email en minúsculas para detectar repetidos."""
        return value.lower()


class CustomerRead(CustomerCreate):
    """Cliente tal como lo devuelve la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int


class OrderItemCreate(BaseModel):
    """Una línea de un pedido nuevo."""

    product_id: int
    quantity: int = Field(gt=0, le=1000)


class OrderCreate(BaseModel):
    """Datos para crear un pedido."""

    customer_id: int
    items: list[OrderItemCreate] = Field(min_length=1)

    @field_validator("items")
    @classmethod
    def reject_repeated_products(cls, items):
        """Cada producto puede aparecer en una sola línea."""
        if len({item.product_id for item in items}) != len(items):
            raise ValueError("Hay productos repetidos")
        return items


class OrderItemRead(OrderItemCreate):
    """Línea de pedido tal como la devuelve la API."""

    model_config = ConfigDict(from_attributes=True)

    unit_price: Decimal


class OrderRead(BaseModel):
    """Pedido tal como lo devuelve la API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    created_at: datetime
    items: list[OrderItemRead]

    @computed_field
    @property
    def total(self) -> Decimal:
        """Importe del pedido, calculado a partir de sus líneas."""
        return sum((i.unit_price * i.quantity for i in self.items), Decimal("0"))

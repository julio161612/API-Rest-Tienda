"""Forma de los datos que entran y salen de la API."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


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

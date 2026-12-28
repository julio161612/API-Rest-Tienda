"""Endpoints de pedidos."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import Customer, Order, OrderItem, Product
from app.schemas import OrderCreate, OrderItemCreate, OrderRead

router = APIRouter(prefix="/orders", tags=["orders"])
DbSession = Annotated[Session, Depends(get_db)]


def get_order_or_404(order_id: int, db: DbSession) -> Order:
    """Busca un pedido y responde 404 si no existe."""
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(404, "Pedido no encontrado")
    return order


FoundOrder = Annotated[Order, Depends(get_order_or_404)]


def reserve_stock(db: Session, item: OrderItemCreate) -> OrderItem:
    """Resta el stock en una sola operación y prepara la línea con el precio actual."""
    product = db.get(Product, item.product_id)
    if product is None:
        raise HTTPException(404, f"Producto {item.product_id} no encontrado")
    result = db.execute(
        update(Product)
        .where(Product.id == item.product_id, Product.stock >= item.quantity)
        .values(stock=Product.stock - item.quantity)
    )
    if result.rowcount == 0:
        raise HTTPException(409, f"Sin stock suficiente de {product.name}")
    return OrderItem(
        product_id=product.id, quantity=item.quantity, unit_price=product.price
    )


@router.post("", response_model=OrderRead, status_code=201)
def create_order(data: OrderCreate, db: DbSession):
    """Crea un pedido y descuenta el stock: o se guarda todo o nada."""
    if db.get(Customer, data.customer_id) is None:
        raise HTTPException(404, "Cliente no encontrado")
    items = [reserve_stock(db, item) for item in data.items]
    order = Order(customer_id=data.customer_id, items=items)
    db.add(order)
    db.commit()
    return order


@router.get("", response_model=list[OrderRead])
def list_orders(db: DbSession):
    """Lista los pedidos con sus líneas."""
    query = select(Order).options(selectinload(Order.items)).order_by(Order.id)
    return db.scalars(query).all()


@router.get("/{order_id}", response_model=OrderRead)
def read_order(order: FoundOrder):
    """Devuelve un pedido."""
    return order


@router.delete("/{order_id}", status_code=204)
def cancel_order(order: FoundOrder, db: DbSession):
    """Anula un pedido y devuelve su stock."""
    removed = db.execute(
        delete(OrderItem)
        .where(OrderItem.order_id == order.id)
        .returning(OrderItem.product_id, OrderItem.quantity)
    ).all()
    for product_id, quantity in removed:
        db.execute(
            update(Product)
            .where(Product.id == product_id)
            .values(stock=Product.stock + quantity)
        )
    db.execute(delete(Order).where(Order.id == order.id))
    db.commit()

import pytest


@pytest.fixture
def order(client, ana_id, keyboard_id):
    """Un pedido de 2 teclados."""
    items = [{"product_id": keyboard_id, "quantity": 2}]
    data = {"customer_id": ana_id, "items": items}
    return client.post("/orders", json=data).json()


def stock_of(client, product_id):
    return client.get(f"/products/{product_id}").json()["stock"]


def test_create_order_discounts_stock(client, keyboard_id, order):
    assert order["total"] == "39.98"
    assert stock_of(client, keyboard_id) == 3


def test_order_without_stock_changes_nothing(client, ana_id, keyboard_id):
    mouse = client.post("/products", json={"name": "Raton", "price": "9.50"}).json()
    items = [
        {"product_id": keyboard_id, "quantity": 1},
        {"product_id": mouse["id"], "quantity": 1},
    ]
    response = client.post("/orders", json={"customer_id": ana_id, "items": items})

    assert response.status_code == 409
    assert stock_of(client, keyboard_id) == 5
    assert client.get("/orders").json() == []


def test_order_keeps_old_price(client, keyboard_id, order):
    data = {"name": "Teclado", "price": "30.00", "stock": 3}
    client.put(f"/products/{keyboard_id}", json=data)

    assert client.get(f"/orders/{order['id']}").json()["total"] == "39.98"


def test_cancel_order_restores_stock(client, keyboard_id, order):
    assert client.delete(f"/orders/{order['id']}").status_code == 204
    assert client.delete(f"/orders/{order['id']}").status_code == 404
    assert stock_of(client, keyboard_id) == 5


def test_cannot_delete_used_product_or_customer(client, ana_id, keyboard_id, order):
    assert client.delete(f"/products/{keyboard_id}").status_code == 409
    assert client.delete(f"/customers/{ana_id}").status_code == 409

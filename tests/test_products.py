import pytest


def test_create_and_read_product(client, keyboard_id):
    response = client.get(f"/products/{keyboard_id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": keyboard_id,
        "name": "Teclado",
        "price": "19.99",
        "stock": 5,
    }
    assert len(client.get("/products").json()) == 1


@pytest.mark.parametrize(
    "data",
    [
        {"name": "   ", "price": "1"},
        {"name": "X", "price": "-1"},
        {"name": "X", "price": "1.999"},
        {"name": "X", "price": "1", "stock": -1},
    ],
)
def test_rejects_invalid_product(client, data):
    assert client.post("/products", json=data).status_code == 422
    assert client.get("/products").json() == []


def test_missing_product_returns_404(client):
    assert client.get("/products/99").status_code == 404


def test_replace_product(client, keyboard_id):
    data = {"name": "Teclado", "price": "24.99", "stock": 4}
    response = client.put(f"/products/{keyboard_id}", json=data)

    assert response.status_code == 200
    assert client.get(f"/products/{keyboard_id}").json()["price"] == "24.99"


def test_delete_product(client, keyboard_id):
    assert client.delete(f"/products/{keyboard_id}").status_code == 204
    assert client.get(f"/products/{keyboard_id}").status_code == 404

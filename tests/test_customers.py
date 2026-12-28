def test_create_customer_normalizes_email(client):
    data = {"name": "Ana", "email": "Ana@Example.com"}
    response = client.post("/customers", json=data)

    assert response.status_code == 201
    assert response.json()["email"] == "ana@example.com"


def test_rejects_duplicate_email(client, ana_id):
    data = {"name": "Otra", "email": "ANA@example.com"}

    assert client.post("/customers", json=data).status_code == 409
    assert len(client.get("/customers").json()) == 1


def test_rejects_invalid_email(client):
    data = {"name": "Ana", "email": "no-es-email"}

    assert client.post("/customers", json=data).status_code == 422


def test_replace_and_delete_customer(client, ana_id):
    data = {"name": "Ana Ruiz", "email": "ana@example.com"}

    assert client.put(f"/customers/{ana_id}", json=data).status_code == 200
    assert client.get(f"/customers/{ana_id}").json()["name"] == "Ana Ruiz"
    assert client.delete(f"/customers/{ana_id}").status_code == 204
    assert client.get(f"/customers/{ana_id}").status_code == 404

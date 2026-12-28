"""Carga los datos de ejemplo de "Café Origen" a través de la API.

Necesita la API en marcha y API_KEY en .env:  python -m scripts.load_demo
"""

import httpx

from app.config import get_settings

CUSTOMERS = {
    "laura": ("Laura Gómez", "laura.gomez@example.com"),
    "marcos": ("Marcos Díaz", "marcos.diaz@example.com"),
    "elena": ("Elena Ruiz", "elena.ruiz@example.com"),
}

PRODUCTS = {
    "etiopia": ("Café de Etiopía 250 g", "9.90", 30),
    "colombia": ("Café de Colombia 1 kg", "18.50", 40),
    "gotero": ("Gotero V60", "22.00", 20),
    "filtros": ("Filtros V60 (100 unidades)", "6.50", 60),
    "embolo": ("Cafetera de émbolo", "24.95", 15),
    "molinillo": ("Molinillo manual", "39.00", 12),
    "taza": ("Taza de cerámica", "12.00", 25),
}

# (cliente, {producto: cantidad})
ORDERS = [
    ("laura", {"gotero": 1, "filtros": 1, "etiopia": 1}),
    ("marcos", {"colombia": 3, "embolo": 1}),
    ("elena", {"molinillo": 1, "taza": 2, "etiopia": 1}),
    ("laura", {"filtros": 2, "etiopia": 1}),
]


def load_demo(client: httpx.Client) -> bool:
    """Crea clientes, productos y pedidos. Devuelve False si ya estaban cargados."""
    customer_ids = {}
    for key, (name, email) in CUSTOMERS.items():
        response = client.post("/customers", json={"name": name, "email": email})
        if response.status_code == 409:
            return False
        response.raise_for_status()
        customer_ids[key] = response.json()["id"]

    product_ids = {}
    for key, (name, price, stock) in PRODUCTS.items():
        data = {"name": name, "price": price, "stock": stock}
        response = client.post("/products", json=data)
        response.raise_for_status()
        product_ids[key] = response.json()["id"]

    for customer, lines in ORDERS:
        items = [
            {"product_id": product_ids[key], "quantity": quantity}
            for key, quantity in lines.items()
        ]
        data = {"customer_id": customer_ids[customer], "items": items}
        client.post("/orders", json=data).raise_for_status()

    return True


if __name__ == "__main__":
    headers = {"X-API-Key": get_settings().api_key}
    with httpx.Client(base_url="http://127.0.0.1:8000", headers=headers) as api:
        if load_demo(api):
            print("Datos de Café Origen cargados.")
        else:
            print("Los datos ya estaban cargados; no se ha creado nada.")

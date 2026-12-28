"""Piezas comunes de los tests."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.config import Settings, get_settings
from app.database import Base, create_db_engine, get_db
from app.main import app

API_KEY = "clave-de-prueba"


@pytest.fixture
def client(tmp_path):
    """API de pruebas con una base de datos nueva y su propia clave."""
    engine = create_db_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)

    def get_test_db():
        with TestSession() as session:
            yield session

    app.dependency_overrides[get_db] = get_test_db
    app.dependency_overrides[get_settings] = lambda: Settings(api_key=API_KEY)
    yield TestClient(app, headers={"X-API-Key": API_KEY})
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def keyboard_id(client):
    data = {"name": "Teclado", "price": "19.99", "stock": 5}
    return client.post("/products", json=data).json()["id"]


@pytest.fixture
def ana_id(client):
    data = {"name": "Ana", "email": "ana@example.com"}
    return client.post("/customers", json=data).json()["id"]

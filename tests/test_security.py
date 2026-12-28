import pytest

from app.config import Settings, get_settings
from app.main import app


@pytest.mark.parametrize("path", ["/products", "/customers", "/orders"])
@pytest.mark.parametrize("key", ["", "otra-clave"])
def test_rejects_missing_or_wrong_key(client, path, key):
    assert client.get(path, headers={"X-API-Key": key}).status_code == 401


def test_closed_without_configured_key(client):
    app.dependency_overrides[get_settings] = lambda: Settings(api_key="")

    assert client.get("/products").status_code == 503

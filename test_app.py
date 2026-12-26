import pytest
from fastapi.testclient import TestClient

import app as inventory_app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_database = tmp_path / "test_inventory.db"
    monkeypatch.setattr(inventory_app, "DATABASE", str(test_database))
    with TestClient(inventory_app.app) as test_client:
        yield test_client


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "database": "connected"}


def test_create_and_list_product(client):
    response = client.post(
        "/products",
        json={"name": "Arduino Uno", "price": 450, "quantity": 10},
    )
    assert response.status_code == 201
    product_id = response.json()["id"]
    listing = client.get("/products")
    assert listing.status_code == 200
    assert len(listing.json()) == 1
    assert listing.json()[0]["id"] == product_id


def test_product_is_saved_in_database(client):
    created = client.post(
        "/products",
        json={"name": "Laptop", "price": 45000, "quantity": 5},
    )
    product_id = created.json()["id"]
    fetched = client.get(f"/products/{product_id}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Laptop"


def test_get_update_and_delete_product(client):
    created = client.post(
        "/products",
        json={"name": "Arduino Uno", "price": 450, "quantity": 10},
    )
    product_id = created.json()["id"]
    fetched = client.get(f"/products/{product_id}")
    assert fetched.status_code == 200

    updated = client.put(
        f"/products/{product_id}",
        json={"name": "Arduino Uno R3", "price": 500, "quantity": 15},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Arduino Uno R3"

    deleted = client.delete(f"/products/{product_id}")
    assert deleted.status_code == 200
    assert client.get(f"/products/{product_id}").status_code == 404


def test_missing_product_returns_404(client):
    assert client.get("/products/999").status_code == 404


def test_invalid_product_data_is_rejected(client):
    response = client.post(
        "/products",
        json={"name": "A", "price": -1, "quantity": -2},
    )
    assert response.status_code == 422

from fastapi.testclient import TestClient

from app import app, inventory

client = TestClient(app)


def setup_function():
    inventory.clear()


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_and_list_product():
    response = client.post(
        "/products",
        json={"name": "Arduino Uno", "price": 450, "quantity": 10},
    )
    assert response.status_code == 201
    assert response.json()["id"] == 1

    listing = client.get("/products")
    assert listing.status_code == 200
    assert len(listing.json()) == 1


def test_get_update_and_delete_product():
    created = client.post(
        "/products",
        json={"name": "Arduino Uno", "price": 450, "quantity": 10},
    )
    product_id = created.json()["id"]

    fetched = client.get(f"/products/{product_id}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Arduino Uno"

    updated = client.put(
        f"/products/{product_id}",
        json={"name": "Arduino Uno R3", "price": 500, "quantity": 15},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Arduino Uno R3"

    deleted = client.delete(f"/products/{product_id}")
    assert deleted.status_code == 200
    assert client.get(f"/products/{product_id}").status_code == 404


def test_invalid_product_data_is_rejected():
    response = client.post(
        "/products",
        json={"name": "A", "price": -1, "quantity": -2},
    )
    assert response.status_code == 422

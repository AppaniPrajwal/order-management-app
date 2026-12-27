import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Order Management API"
    }


def test_login_success():
    response = client.post(
        "/login",
        json={"username": "alice", "password": "alice123"}
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_invalid_password():
    response = client.post(
        "/login",
        json={"username": "alice", "password": "wrongpassword"}
    )

    assert response.status_code == 401


def test_orders_without_token():
    response = client.get("/orders")
		
    assert response.status_code == 401
def test_create_order_with_negative_amount():
    login_response = client.post(
        "/login",
        json={"username": "alice", "password": "alice123"}
    )

    token = login_response.json()["access_token"]

    response = client.post(
        "/orders",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "product": "Laptop",
            "amount": -500,
            "quantity": 1
        }
   )
    assert response.status_code == 422


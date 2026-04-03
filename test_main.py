import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# --- 1. TEST ALUR AUTENTIKASI (Login) ---
def test_login_success():
    response = client.post("/token", data={"username": "admin_alim", "password": "password123"})
    assert response.status_code == 200
    assert "access_token" in response.json()

# --- 2. TEST CRUD OPERASIONAL (Read Items) ---
def test_read_items_authenticated():
    # Login dulu sebagai user_biasa
    login = client.post("/token", data={"username": "user_biasa", "password": "password123"})
    token = login.json()["access_token"]
    
    response = client.get("/items/", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200

# --- 3. TEST PENGUJIAN RBAC (Access Denied) ---
def test_delete_item_as_user_denied():
    # Login sebagai 'user_biasa' (Bukan Admin)
    login = client.post("/token", data={"username": "user_biasa", "password": "password123"})
    token = login.json()["access_token"]
    
    # Mencoba menghapus (Harusnya 403 Forbidden)
    response = client.delete("/items/1", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403
    assert response.json()["detail"] == "Access Denied: Anda bukan Admin"
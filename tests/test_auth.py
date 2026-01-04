import pytest
from fastapi import status

def test_register_user(client):
    user_data = {
        "username": "newuser",
        "password": "newpassword123",
        "email": "new@example.com",
        "full_name": "New User"
    }
    response = client.post("/auth/register", json=user_data)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "new@example.com"
    assert data["full_name"] == "New User"
    assert "password" not in data
    assert "hashed_password" not in data
    assert "id" in data
    assert "created_at" in data

def test_register_duplicate_username(client):
    user_data = {
        "username": "duplicate",
        "password": "password123"
    }
    response = client.post("/auth/register", json=user_data)
    assert response.status_code == 200
    response = client.post("/auth/register", json=user_data)
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]

def test_login_success(client):
    user_data = {
        "username": "loginuser",
        "password": "loginpass123"
    }
    client.post("/auth/register", json=user_data)
    login_data = {
        "username": "loginuser",
        "password": "loginpass123"
    }
    response = client.post("/auth/token", data=login_data)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password(client):
    user_data = {
        "username": "loginuser2",
        "password": "correctpass"
    }
    client.post("/auth/register", json=user_data)
    login_data = {
        "username": "loginuser2",
        "password": "wrongpass"
    }
    response = client.post("/auth/token", data=login_data)
    assert response.status_code == 401
    assert "incorrect" in response.json()["detail"].lower()

def test_login_nonexistent_user(client):
    login_data = {
        "username": "nonexistent",
        "password": "password"
    }
    response = client.post("/auth/token", data=login_data)
    assert response.status_code == 401

def test_get_me_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401

def test_get_me_with_token(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
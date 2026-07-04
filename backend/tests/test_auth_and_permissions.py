from __future__ import annotations

from tests.conftest import auth_headers


def test_register_login_and_fetch_current_user(client):
    register_response = client.post(
        "/api/auth/register",
        json={"username": "alice", "password": "password123"},
    )
    assert register_response.status_code == 200
    assert register_response.json()["role"] == "user"

    login_response = client.post(
        "/api/auth/login",
        json={"username": "alice", "password": "password123"},
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    me_response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_response.status_code == 200
    assert me_response.json()["username"] == "alice"


def test_only_admin_can_create_knowledge_base(client):
    client.post("/api/auth/register", json={"username": "bob", "password": "password123"})
    user_headers = auth_headers(client, "bob", "password123")

    forbidden_response = client.post(
        "/api/knowledge-bases",
        json={"name": "Product KB", "description": "demo"},
        headers=user_headers,
    )
    assert forbidden_response.status_code == 403

    admin_headers = auth_headers(client, "admin", "123456")
    ok_response = client.post(
        "/api/knowledge-bases",
        json={"name": "Product KB", "description": "demo"},
        headers=admin_headers,
    )
    assert ok_response.status_code == 200
    assert ok_response.json()["name"] == "Product KB"

# Tests for registration, login, profile, and invalid-token auth flows.
from tests.utils.factories import user_payload


async def test_register(client):
    payload = user_payload()
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["email"] == payload["email"].lower()
    assert "id" in body


async def test_login(client):
    payload = user_payload()
    await client.post("/api/v1/auth/register", json=payload)
    response = await client.post("/api/v1/auth/login", json=payload)
    assert response.status_code == 200, response.text
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


async def test_me(client):
    payload = user_payload()
    await client.post("/api/v1/auth/register", json=payload)
    login_response = await client.post("/api/v1/auth/login", json=payload)
    token = login_response.json()["access_token"]
    response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, response.text
    assert response.json()["email"] == payload["email"].lower()


async def test_invalid_token(client):
    response = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalid-token"})
    assert response.status_code == 401

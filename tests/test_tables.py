# Tests for authenticated multiplication-table query CRUD endpoints.
from tests.utils.factories import multiply_payload, table_payload


async def test_multiply_two_numbers(client):
    response = await client.post("/api/v1/tables/multiply", json=multiply_payload(6, 7))
    assert response.status_code == 200, response.text
    assert response.json() == {"left": 6, "right": 7, "result": 42}


async def test_create(client, auth_headers):
    response = await client.post("/api/v1/tables", json=table_payload(7), headers=auth_headers)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["number"] == 7
    assert len(body["table_values"]) == 10
    assert body["table_values"][6] == {"multiplier": 7, "result": 49}


async def test_list(client, auth_headers):
    await client.post("/api/v1/tables", json=table_payload(3), headers=auth_headers)
    await client.post("/api/v1/tables", json=table_payload(4), headers=auth_headers)
    response = await client.get("/api/v1/tables?offset=0&limit=20&sort_by=id&sort_order=asc", headers=auth_headers)
    assert response.status_code == 200, response.text
    body = response.json()
    assert len(body) >= 2
    assert any(item["number"] == 3 for item in body)
    assert any(item["number"] == 4 for item in body)


async def test_get(client, auth_headers):
    created = await client.post("/api/v1/tables", json=table_payload(8), headers=auth_headers)
    query_id = created.json()["id"]
    response = await client.get(f"/api/v1/tables/{query_id}", headers=auth_headers)
    assert response.status_code == 200, response.text
    assert response.json()["number"] == 8


async def test_update(client, auth_headers):
    created = await client.post("/api/v1/tables", json=table_payload(2), headers=auth_headers)
    query_id = created.json()["id"]
    response = await client.patch(f"/api/v1/tables/{query_id}", json=table_payload(9), headers=auth_headers)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["number"] == 9
    assert body["table_values"][9] == {"multiplier": 10, "result": 90}


async def test_delete(client, auth_headers):
    created = await client.post("/api/v1/tables", json=table_payload(6), headers=auth_headers)
    query_id = created.json()["id"]
    delete_response = await client.delete(f"/api/v1/tables/{query_id}", headers=auth_headers)
    assert delete_response.status_code == 204, delete_response.text
    get_response = await client.get(f"/api/v1/tables/{query_id}", headers=auth_headers)
    assert get_response.status_code == 404


async def test_create_rejects_number_outside_allowed_range(client, auth_headers):
    response = await client.post("/api/v1/tables", json=table_payload(11), headers=auth_headers)
    assert response.status_code == 422

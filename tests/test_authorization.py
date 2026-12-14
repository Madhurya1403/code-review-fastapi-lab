from fastapi.testclient import TestClient

from tests.conftest import register_and_login


def test_unauthenticated_access_rejected(client: TestClient) -> None:
    assert client.get("/tasks").status_code == 401
    assert client.post("/tasks", json={"title": "Unauth"}).status_code == 401
    assert client.get("/tasks/1").status_code == 401
    assert client.patch("/tasks/1", json={"title": "Unauth"}).status_code == 401
    assert client.patch("/tasks/1/status", json={"status": "COMPLETED"}).status_code == 401
    assert client.delete("/tasks/1").status_code == 401


def test_user_cannot_access_or_modify_other_users_tasks(client: TestClient) -> None:
    alice_headers = register_and_login(
        client, email="alice@example.com", username="alice", password="Password123!"
    )
    bob_headers = register_and_login(
        client, email="bob@example.com", username="bob", password="Password123!"
    )

    create_resp = client.post(
        "/tasks",
        headers=alice_headers,
        json={"title": "Alice's private task"},
    )
    assert create_resp.status_code == 201
    task_id = create_resp.json()["id"]

    # Bob's task list must not include Alice's task
    bob_list = client.get("/tasks", headers=bob_headers)
    assert bob_list.status_code == 200
    assert bob_list.json() == []

    # Bob cannot retrieve, update, change status, or delete Alice's task
    assert client.get(f"/tasks/{task_id}", headers=bob_headers).status_code == 403
    assert (
        client.patch(f"/tasks/{task_id}", headers=bob_headers, json={"title": "Hacked"}).status_code
        == 403
    )
    assert (
        client.patch(
            f"/tasks/{task_id}/status",
            headers=bob_headers,
            json={"status": "COMPLETED"},
        ).status_code
        == 403
    )
    assert client.delete(f"/tasks/{task_id}", headers=bob_headers).status_code == 403

    # Verify Alice's task is intact
    alice_get = client.get(f"/tasks/{task_id}", headers=alice_headers)
    assert alice_get.status_code == 200
    assert alice_get.json()["title"] == "Alice's private task"
    assert alice_get.json()["status"] == "TODO"

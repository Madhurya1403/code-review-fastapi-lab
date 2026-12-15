from fastapi.testclient import TestClient

from tests.conftest import register_and_login


def test_create_and_list_tasks(client: TestClient) -> None:
    headers = register_and_login(client)

    create_resp = client.post(
        "/tasks",
        headers=headers,
        json={
            "title": "Write experiment specification",
            "description": "Document all functional and security requirements",
            "priority": "HIGH",
            "deadline": "2026-12-31T23:59:00Z",
        },
    )
    assert create_resp.status_code == 201
    task = create_resp.json()
    assert task["title"] == "Write experiment specification"
    assert task["status"] == "TODO"
    assert task["priority"] == "HIGH"
    assert task["deadline"] is not None
    assert "id" in task
    assert "owner_id" in task

    list_resp = client.get("/tasks", headers=headers)
    assert list_resp.status_code == 200
    tasks = list_resp.json()
    assert len(tasks) == 1
    assert tasks[0]["id"] == task["id"]


def test_get_update_status_and_delete_task(client: TestClient) -> None:
    headers = register_and_login(client)
    create_resp = client.post(
        "/tasks",
        headers=headers,
        json={"title": "Initial task", "priority": "LOW"},
    )
    task_id = create_resp.json()["id"]

    get_resp = client.get(f"/tasks/{task_id}", headers=headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["title"] == "Initial task"

    patch_resp = client.patch(
        f"/tasks/{task_id}",
        headers=headers,
        json={"title": "Updated task", "priority": "MEDIUM"},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["title"] == "Updated task"
    assert patch_resp.json()["priority"] == "MEDIUM"

    status_resp = client.patch(
        f"/tasks/{task_id}/status",
        headers=headers,
        json={"status": "COMPLETED"},
    )
    assert status_resp.status_code == 200
    assert status_resp.json()["status"] == "COMPLETED"

    del_resp = client.delete(f"/tasks/{task_id}", headers=headers)
    assert del_resp.status_code == 204

    after_del = client.get(f"/tasks/{task_id}", headers=headers)
    assert after_del.status_code == 404


def test_task_filtering_by_status_and_priority(client: TestClient) -> None:
    headers = register_and_login(client)
    client.post(
        "/tasks",
        headers=headers,
        json={"title": "Task 1", "status": "TODO", "priority": "HIGH"},
    )
    client.post(
        "/tasks",
        headers=headers,
        json={"title": "Task 2", "status": "COMPLETED", "priority": "LOW"},
    )

    resp = client.get("/tasks?status=TODO&priority=HIGH", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["title"] == "Task 1"


def test_task_validation_errors(client: TestClient) -> None:
    headers = register_and_login(client)

    empty_title = client.post("/tasks", headers=headers, json={"title": "   "})
    assert empty_title.status_code == 422

    long_title = client.post("/tasks", headers=headers, json={"title": "x" * 201})
    assert long_title.status_code == 422

    bad_status = client.post("/tasks", headers=headers, json={"title": "Valid", "status": "DONE"})
    assert bad_status.status_code == 422

    bad_priority = client.post(
        "/tasks", headers=headers, json={"title": "Valid", "priority": "URGENT"}
    )
    assert bad_priority.status_code == 422

    bad_deadline = client.post(
        "/tasks", headers=headers, json={"title": "Valid", "deadline": "not-a-date"}
    )
    assert bad_deadline.status_code == 422


def test_task_not_found(client: TestClient) -> None:
    headers = register_and_login(client)
    assert client.get("/tasks/99999", headers=headers).status_code == 404
    assert client.patch("/tasks/99999", headers=headers, json={"title": "X"}).status_code == 404
    assert client.delete("/tasks/99999", headers=headers).status_code == 404


def test_task_list_pagination(client: TestClient) -> None:
    headers = register_and_login(client)
    for i in range(5):
        resp = client.post("/tasks", headers=headers, json={"title": f"Task {i}"})
        assert resp.status_code == 201

    page_1 = client.get("/tasks?limit=2&offset=0", headers=headers)
    assert page_1.status_code == 200
    assert len(page_1.json()) == 2

    page_2 = client.get("/tasks?limit=2&offset=2", headers=headers)
    assert page_2.status_code == 200
    assert len(page_2.json()) == 2

    page_3 = client.get("/tasks?limit=2&offset=4", headers=headers)
    assert page_3.status_code == 200
    assert len(page_3.json()) == 1

    assert client.get("/tasks?limit=0", headers=headers).status_code == 422
    assert client.get("/tasks?offset=-1", headers=headers).status_code == 422

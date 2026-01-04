import pytest
from fastapi import status

def test_create_task(client, auth_headers, test_task_data):
    response = client.post("/tasks/", json=test_task_data, headers=auth_headers)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["description"] == "Test Description"
    assert data["status"] == "todo"
    assert "id" in data
    assert "created_at" in data

def test_create_task_unauthorized(client, test_task_data):
    response = client.post("/tasks/", json=test_task_data)
    assert response.status_code == 401

def test_get_all_tasks_empty(client, auth_headers):
    response = client.get("/tasks/", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []

def test_get_all_tasks_with_data(client, auth_headers):
    task_data = {"title": "Task 1", "status": "todo"}
    client.post("/tasks/", json=task_data, headers=auth_headers)
    task_data = {"title": "Task 2", "status": "in_progress"}
    client.post("/tasks/", json=task_data, headers=auth_headers)
    response = client.get("/tasks/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Task 1"
    assert data[1]["title"] == "Task 2"

def test_get_task_by_id(client, auth_headers):
    task_data = {"title": "Get Task", "description": "Test"}
    response = client.post("/tasks/", json=task_data, headers=auth_headers)
    task_id = response.json()["id"]
    response = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == "Get Task"
    assert data["description"] == "Test"

def test_get_nonexistent_task(client, auth_headers):
    response = client.get("/tasks/999", headers=auth_headers)
    assert response.status_code == 404

def test_update_task(client, auth_headers):
    task_data = {"title": "Original", "status": "todo"}
    response = client.post("/tasks/", json=task_data, headers=auth_headers)
    task_id = response.json()["id"]
    update_data = {"title": "Updated", "status": "done"}
    response = client.put(f"/tasks/{task_id}", json=update_data, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated"
    assert data["status"] == "done"

def test_patch_task(client, auth_headers):
    task_data = {"title": "Original", "status": "todo"}
    response = client.post("/tasks/", json=task_data, headers=auth_headers)
    task_id = response.json()["id"]
    patch_data = {"status": "in_progress"}
    response = client.patch(f"/tasks/{task_id}", json=patch_data, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Original"
    assert data["status"] == "in_progress"

def test_delete_task(client, auth_headers):
    task_data = {"title": "To Delete", "status": "todo"}
    response = client.post("/tasks/", json=task_data, headers=auth_headers)
    task_id = response.json()["id"]
    response = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 204
    response = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 404

def test_delete_nonexistent_task(client, auth_headers):
    response = client.delete("/tasks/999", headers=auth_headers)
    assert response.status_code == 404

def test_get_tasks_with_filter(client, auth_headers):
    client.post("/tasks/", json={"title": "Task 1", "status": "todo"}, headers=auth_headers)
    client.post("/tasks/", json={"title": "Task 2", "status": "done"}, headers=auth_headers)
    client.post("/tasks/", json={"title": "Task 3", "status": "todo"}, headers=auth_headers)
    response = client.get("/tasks/?status=todo", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(task["status"] == "todo" for task in data)

def test_pagination(client, auth_headers):
    for i in range(15):
        client.post("/tasks/", json={"title": f"Task {i}"}, headers=auth_headers)
    response = client.get("/tasks/?skip=5&limit=5", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5
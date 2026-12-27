import pytest


@pytest.fixture
def task(client, admin):
    client.post("/projects", json={"name": "Event"}, headers=admin)
    response = client.post("/tasks", json={"title": "Book hall", "project_id": 1}, headers=admin)
    return response.json()


def test_create_task(task):
    assert task["title"] == "Book hall"
    assert task["status"] == "open"


def test_update_task(client, admin, task):
    new_data = {"title": "Book big hall", "priority": "high"}
    response = client.put(f"/tasks/{task['id']}", json=new_data, headers=admin)
    assert response.status_code == 200
    assert response.json()["title"] == "Book big hall"


def test_filter_tasks(client, admin, task):
    client.post("/tasks", json={"title": "Send invitations", "project_id": 1}, headers=admin)
    response = client.get("/tasks?title=hall", headers=admin)
    assert len(response.json()) == 1

def test_developer_cannot_create_task(client, developer):
    response = client.post("/tasks", json={"title": "Send invitations", "project_id": 1}, headers=developer)
    assert response.status_code == 403
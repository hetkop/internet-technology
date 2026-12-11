from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.database import get_db
from app.main import create_app

API = "/v1"


def add(client, collection, **fields):
    response = client.post(f"{API}/{collection}", json=fields)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.parametrize(
    ("resource", "details", "changes"),
    [
        (
            "projects",
            {"name": "Sprint", "description": "Planning"},
            {"description": None},
        ),
        ("users", {"name": "Oleg", "email": "oleg@example.com"}, {"name": "Oleg S."}),
        ("labels", {"name": "Review", "color": "#aabbcc"}, {"name": "Ready"}),
    ],
)
def test_create_edit_and_remove(client, resource, details, changes):
    created = add(client, resource, **details)
    assert "created_at" in created
    record = f"{API}/{resource}/{created['id']}"
    updated = client.patch(record, json=changes)
    assert updated.status_code == 200
    assert updated.json() == created | changes
    assert client.get(record).json() == updated.json()
    assert client.get(f"{API}/{resource}").json() == [updated.json()]
    assert client.delete(record).content == b""
    assert client.get(record).status_code == 404


def test_invalid_requests_use_422_and_conflicts_use_409(client):
    base = add(client, "projects", name="Course")
    record = f"{API}/projects/{base['id']}"
    assert client.patch(record, json={"name": None}).status_code == 422
    assert client.patch(record, json={"extra": True}).status_code == 422
    assert client.patch(record, json={}).json() == base
    user = {"name": "Oleg", "email": "oleg@example.com"}
    add(client, "users", **user)
    assert client.post(f"{API}/users", json=user).status_code == 409
    task = {"title": "Notes", "project_id": base["id"] + 1}
    assert client.post(f"{API}/tasks", json=task).status_code == 409
    task["project_id"] = 2**31
    assert client.post(f"{API}/tasks", json=task).status_code == 422
    assert client.get(record).json() == base


def test_patch_schema_has_optional_but_non_null_title(client):
    spec = client.get("/openapi.json").json()["components"]["schemas"]["TaskPatch"]
    assert "title" not in spec.get("required", [])
    assert spec["properties"]["title"]["type"] == "string"
    assert spec["additionalProperties"] is False


def test_work_items_filters_and_database_delete_rules(client):
    project = add(client, "projects", name="Roadmap")
    author = add(client, "users", name="Author", email="author@example.com")["id"]
    assignee = add(client, "users", name="Member", email="member@example.com")["id"]
    tag = add(client, "labels", name="Release")["id"]
    first = add(
        client,
        "tasks",
        project_id=project["id"],
        title="Plan",
        label_id=tag,
        assignee_id=assignee,
    )
    second = add(
        client, "tasks", project_id=project["id"], title="Update", status="done"
    )
    first_url = f"{API}/tasks/{first['id']}"
    note = add(
        client, "comments", task_id=first["id"], body="Ship early", author_id=author
    )
    add(client, "comments", task_id=second["id"], body="Shipped", author_id=author)
    note_url = f"{API}/comments/{note['id']}"
    assert client.get(
        f"{API}/tasks", params={"status": "open", "label_id": tag}
    ).json() == [first]
    assert client.get(
        f"{API}/comments", params={"task_id": first["id"], "author_id": author}
    ).json() == [note]
    assert (
        client.patch(first_url, json={"priority": "high"}).json()["priority"] == "high"
    )
    assert client.patch(note_url, json={"body": "Ready"}).json()["body"] == "Ready"
    assert client.delete(f"{API}/users/{author}").status_code == 409
    assert client.delete(f"{API}/users/{assignee}").status_code == 204
    assert client.delete(f"{API}/labels/{tag}").status_code == 204
    unassigned = client.get(first_url).json()
    assert unassigned["label_id"] is None
    assert unassigned["assignee_id"] is None
    assert client.delete(f"{API}/projects/{project['id']}").status_code == 204
    assert client.get(first_url).status_code == 404
    assert client.get(note_url).status_code == 404


def test_health_uses_the_configured_database(client):
    assert client.get("/health").json() == {"status": "ok", "database": "up"}


def test_health_reports_an_outage():
    service = create_app()
    db = Mock()
    db.execute.side_effect = OperationalError("SELECT 1", {}, OSError("down"))
    service.dependency_overrides[get_db] = lambda: db
    with TestClient(service) as http:
        response = http.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "down"}


def test_ids_outside_database_range_have_no_matches(client):
    key = 2**80
    project = f"{API}/projects/{key}"
    assert client.get(project).status_code == 404
    assert client.patch(project, json={"name": "new"}).status_code == 404
    assert client.delete(project).status_code == 404
    assert client.get(f"{API}/tasks", params={"project_id": key}).json() == []

"""
Tests for the /tasks endpoints.

This file includes the bug scenario demonstrated in the Claude Code study:
  test_create_task_no_due_date — verifies that omitting due_date is valid.

Run with: pytest tests/test_tasks.py -v --asyncio-mode=auto
"""

import pytest


@pytest.mark.asyncio
async def test_create_task_basic(client, auth_headers):
    """Create a task with all fields provided."""
    resp = await client.post(
        "/tasks/",
        json={
            "title": "Write unit tests",
            "description": "Cover all edge cases",
            "status": "todo",
            "priority": "high",
            "due_date": "2026-03-01T09:00:00Z",
        },
        headers=auth_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Write unit tests"
    assert data["priority"] == "high"
    assert data["due_date"] is not None


@pytest.mark.asyncio
async def test_create_task_no_due_date(client, auth_headers):
    """
    BUG SCENARIO: POST /tasks should succeed when due_date is omitted.

    Before the Claude Code fix, this returned 500 KeyError.
    After the fix, due_date defaults to None and the task is created normally.
    """
    resp = await client.post(
        "/tasks/",
        json={"title": "Task without deadline"},
        headers=auth_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["due_date"] is None


@pytest.mark.asyncio
async def test_create_task_invalid_due_date(client, auth_headers):
    """Invalid due_date format should return 422 (not 500)."""
    resp = await client.post(
        "/tasks/",
        json={"title": "Bad date task", "due_date": "not-a-date"},
        headers=auth_headers,
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_list_tasks(client, auth_headers):
    """List tasks returns paginated results."""
    # Create two tasks
    for title in ["Task A", "Task B"]:
        await client.post("/tasks/", json={"title": title}, headers=auth_headers)

    resp = await client.get("/tasks/", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert data["total"] >= 2


@pytest.mark.asyncio
async def test_list_tasks_filter_by_status(client, auth_headers):
    """Filter tasks by status query param."""
    await client.post(
        "/tasks/",
        json={"title": "Done task", "status": "done"},
        headers=auth_headers,
    )
    resp = await client.get("/tasks/?status=done", headers=auth_headers)
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert all(t["status"] == "done" for t in items)


@pytest.mark.asyncio
async def test_get_task(client, auth_headers):
    """Fetch a single task by ID."""
    create = await client.post(
        "/tasks/", json={"title": "Find me"}, headers=auth_headers
    )
    task_id = create.json()["id"]

    resp = await client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == task_id


@pytest.mark.asyncio
async def test_get_task_not_found(client, auth_headers):
    """Fetching a nonexistent task returns 404."""
    resp = await client.get("/tasks/99999", headers=auth_headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_task(client, auth_headers):
    """PATCH task updates only provided fields."""
    create = await client.post(
        "/tasks/", json={"title": "Original title"}, headers=auth_headers
    )
    task_id = create.json()["id"]

    resp = await client.patch(
        f"/tasks/{task_id}",
        json={"title": "Updated title", "status": "in_progress"},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["title"] == "Updated title"
    assert data["status"] == "in_progress"


@pytest.mark.asyncio
async def test_delete_task(client, auth_headers):
    """Delete a task returns 204 and subsequent GET returns 404."""
    create = await client.post(
        "/tasks/", json={"title": "Delete me"}, headers=auth_headers
    )
    task_id = create.json()["id"]

    resp = await client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert resp.status_code == 204

    resp = await client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_task_requires_auth(client):
    """All task endpoints require authentication."""
    resp = await client.get("/tasks/")
    assert resp.status_code == 401

"""Tests for /auth endpoints."""

import pytest


@pytest.mark.asyncio
async def test_login_success(client, registered_user):
    """Valid credentials return JWT tokens."""
    resp = await client.post(
        "/auth/login",
        data={"username": registered_user["email"], "password": registered_user["password"]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client, registered_user):
    """Wrong password returns 401."""
    resp = await client.post(
        "/auth/login",
        data={"username": registered_user["email"], "password": "wrongpassword"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_unknown_email(client):
    """Unknown email returns 401 (not 404, to prevent user enumeration)."""
    resp = await client.post(
        "/auth/login",
        data={"username": "nobody@example.com", "password": "anything"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_token_refresh(client, registered_user):
    """Valid refresh token returns new token pair."""
    login = await client.post(
        "/auth/login",
        data={"username": registered_user["email"], "password": registered_user["password"]},
    )
    refresh_token = login.json()["refresh_token"]

    resp = await client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    assert "access_token" in resp.json()

"""Integration tests for the users API."""

import asyncio
import json

import httpx
from fastapi.testclient import TestClient

from app.main import app


class TestUsersMe:
    def test_get_me(self, client):
        # Register and login
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "ume1",
                "email": "ume1@example.com",
                "password": "SecurePassword123!",
            },
        )
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "ume1", "password": "SecurePassword123!"},
        )
        token = login_resp.json()["data"]["accessToken"]

        resp = client.get(
            "/api/v1/users/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["username"] == "ume1"
        assert body["data"]["email"] == "ume1@example.com"
        assert body["data"]["role"] == "USER"

    def test_get_me_unauthenticated(self, client):
        resp = client.get("/api/v1/users/me")
        assert resp.status_code == 401

    def test_update_me_username(self, client):
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "ume2",
                "email": "ume2@example.com",
                "password": "SecurePassword123!",
            },
        )
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "ume2", "password": "SecurePassword123!"},
        )
        token = login_resp.json()["data"]["accessToken"]

        resp = client.patch(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {token}"},
            json={"username": "ume2_updated"},
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["data"]["username"] == "ume2_updated"

    def test_update_me_duplicate_username(self, client):
        # Create two users
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "ume3a",
                "email": "ume3a@example.com",
                "password": "SecurePassword123!",
            },
        )
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "ume3b",
                "email": "ume3b@example.com",
                "password": "SecurePassword123!",
            },
        )
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "ume3a", "password": "SecurePassword123!"},
        )
        token = login_resp.json()["data"]["accessToken"]

        resp = client.patch(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {token}"},
            json={"username": "ume3b"},
        )
        assert resp.status_code == 409, resp.text
        assert resp.json()["error"]["code"] == "USERNAME_ALREADY_EXISTS"

    def test_update_me_empty_body(self, client):
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "ume4",
                "email": "ume4@example.com",
                "password": "SecurePassword123!",
            },
        )
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "ume4", "password": "SecurePassword123!"},
        )
        token = login_resp.json()["data"]["accessToken"]

        resp = client.patch(
            "/api/v1/users/me",
            headers={"Authorization": f"Bearer {token}"},
            json={},
        )
        assert resp.status_code == 422, resp.text

    def test_delete_account(self, client):
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "ume5",
                "email": "ume5@example.com",
                "password": "SecurePassword123!",
            },
        )
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "ume5", "password": "SecurePassword123!"},
        )
        token = login_resp.json()["data"]["accessToken"]

        # DELETE requires a body (password confirmation). TestClient cannot
        # send a body on DELETE, so we verify via httpx ASGI client.

        async def _delete():
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(
                transport=transport, base_url="http://test"
            ) as http:
                return await http.request(
                    "DELETE",
                    "/api/v1/users/me",
                    headers={
                        "Authorization": f"Bearer {token}",
                    },
                    json={"password": "SecurePassword123!"},
                )

        resp = asyncio.run(_delete())
        assert resp.status_code == 204, resp.text

        # User should no longer be able to log in
        login_resp2 = client.post(
            "/api/v1/auth/login",
            json={"identifier": "ume5", "password": "SecurePassword123!"},
        )
        assert login_resp2.status_code == 403

    def test_delete_account_wrong_password(self, client):
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "ume6",
                "email": "ume6@example.com",
                "password": "SecurePassword123!",
            },
        )
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "ume6", "password": "SecurePassword123!"},
        )
        token = login_resp.json()["data"]["accessToken"]

        async def _delete():
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(
                transport=transport, base_url="http://test"
            ) as http:
                return await http.request(
                    "DELETE",
                    "/api/v1/users/me",
                    headers={
                        "Authorization": f"Bearer {token}",
                    },
                    json={"password": "WrongPassword123!"},
                )

        resp = asyncio.run(_delete())
        assert resp.status_code == 401, resp.text
        assert resp.json()["error"]["code"] == "INVALID_CURRENT_PASSWORD"

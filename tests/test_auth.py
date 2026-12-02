"""Integration tests for the authentication API."""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def _register(client, suffix=""):
    payload = {
        "username": f"user{suffix}",
        "email": f"user{suffix}@example.com",
        "password": "SecurePassword123!",
    }
    return client.post("/api/v1/auth/register", json=payload)


class TestRegister:
    def test_successful_registration(self, client):
        resp = _register(client, "1")
        assert resp.status_code == 201, resp.text
        body = resp.json()
        assert body["success"] is True
        data = body["data"]
        assert data["user"]["username"] == "user1"
        assert data["user"]["email"] == "user1@example.com"
        assert data["user"]["role"] == "USER"
        # With EMAIL_VERIFICATION_ENABLED=false (default), users are auto-verified.
        assert data["user"]["emailVerified"] is True

    def test_duplicate_username(self, client):
        _register(client, "2")
        resp = _register(client, "2")
        assert resp.status_code == 409, resp.text
        body = resp.json()
        assert body["success"] is False
        assert body["error"]["code"] == "USERNAME_ALREADY_EXISTS"

    def test_duplicate_email(self, client):
        _register(client, "3")
        resp = client.post(
            "/api/v1/auth/register",
            json={
                "username": "user3b",
                "email": "user3@example.com",
                "password": "SecurePassword123!",
            },
        )
        assert resp.status_code == 409, resp.text
        body = resp.json()
        assert body["error"]["code"] == "EMAIL_ALREADY_EXISTS"

    def test_validation_error_short_password(self, client):
        resp = client.post(
            "/api/v1/auth/register",
            json={
                "username": "u4",
                "email": "u4@example.com",
                "password": "short",
            },
        )
        assert resp.status_code == 422, resp.text
        body = resp.json()
        assert body["error"]["code"] == "VALIDATION_ERROR"


class TestLogin:
    def test_login_using_username(self, client):
        _register(client, "5")
        resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "user5", "password": "SecurePassword123!"},
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["success"] is True
        data = body["data"]
        assert "accessToken" in data
        assert "refreshToken" in data
        assert data["tokenType"] == "Bearer"
        assert data["expiresIn"] == 900

    def test_login_using_email(self, client):
        _register(client, "6")
        resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "user6@example.com", "password": "SecurePassword123!"},
        )
        assert resp.status_code == 200, resp.text

    def test_invalid_credentials(self, client):
        resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "nonexistent", "password": "WrongPassword123!"},
        )
        assert resp.status_code == 401, resp.text
        body = resp.json()
        assert body["error"]["code"] == "INVALID_CREDENTIALS"


class TestRefresh:
    def test_refresh_rotation(self, client):
        _register(client, "7")
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "user7", "password": "SecurePassword123!"},
        )
        refresh_token = login_resp.json()["data"]["refreshToken"]

        resp = client.post(
            "/api/v1/auth/refresh",
            json={"refreshToken": refresh_token},
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["success"] is True
        new_access = body["data"]["accessToken"]
        new_refresh = body["data"]["refreshToken"]
        assert new_access != login_resp.json()["data"]["accessToken"]
        assert new_refresh != refresh_token

    def test_refresh_reuse_detected(self, client):
        _register(client, "8")
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "user8", "password": "SecurePassword123!"},
        )
        refresh_token = login_resp.json()["data"]["refreshToken"]

        # First rotation consumes the token
        client.post(
            "/api/v1/auth/refresh",
            json={"refreshToken": refresh_token},
        )
        # Reusing the rotated token should be rejected
        resp = client.post(
            "/api/v1/auth/refresh",
            json={"refreshToken": refresh_token},
        )
        assert resp.status_code == 401, resp.text
        assert resp.json()["error"]["code"] in (
            "INVALID_REFRESH_TOKEN",
            "REFRESH_TOKEN_REVOKED",
        )


class TestLogout:
    def test_logout(self, client):
        _register(client, "9")
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "user9", "password": "SecurePassword123!"},
        )
        access_token = login_resp.json()["data"]["accessToken"]

        resp = client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert resp.status_code == 204, resp.text


class TestMe:
    def test_get_me(self, client):
        _register(client, "10")
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "user10", "password": "SecurePassword123!"},
        )
        access_token = login_resp.json()["data"]["accessToken"]

        resp = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["username"] == "user10"
        assert "createdAt" in body["data"]

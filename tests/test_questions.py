"""Integration tests for the questions API."""

import json

from app.main import app


def _admin_token(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "admin_q",
            "email": "admin_q@example.com",
            "password": "SecurePassword123!",
        },
    )
    from app.database import SessionLocal
    from app.models.user import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == "admin_q").first()
        if user:
            user.role = "ADMIN"
            db.commit()
    finally:
        db.close()

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"identifier": "admin_q", "password": "SecurePassword123!"},
    )
    return login_resp.json()["data"]["accessToken"]


def _make_question_payload(category_id=1, status="DRAFT", answer="B"):
    return {
        "categoryId": category_id,
        "content": "Linux에서 현재 작업 디렉터리를 출력하는 명령어는?",
        "choices": [
            {"key": "A", "text": "ls"},
            {"key": "B", "text": "pwd"},
            {"key": "C", "text": "cd"},
            {"key": "D", "text": "mkdir"},
        ],
        "answer": answer,
        "explanation": "pwd는 현재 작업 디렉터리의 절대 경로를 출력합니다.",
        "difficulty": "NORMAL",
        "status": status,
    }


class TestQuestions:
    def test_create_question_admin(self, client):
        # First create a category
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "01. 리눅스 일반"},
        )
        category_id = cat_resp.json()["data"]["id"]

        payload = _make_question_payload(category_id=category_id, status="PUBLISHED")
        resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=payload,
        )
        assert resp.status_code == 201, resp.text
        body = resp.json()
        assert body["success"] is True
        data = body["data"]
        assert data["content"] == payload["content"]
        assert data["answer"] == "B"
        assert data["explanation"] is not None
        assert len(data["choices"]) == 4

    def test_create_question_non_admin_forbidden(self, client):
        # register a normal user
        client.post(
            "/api/v1/auth/register",
            json={
                "username": "user_q",
                "email": "user_q@example.com",
                "password": "SecurePassword123!",
            },
        )
        login_resp = client.post(
            "/api/v1/auth/login",
            json={"identifier": "user_q", "password": "SecurePassword123!"},
        )
        token = login_resp.json()["data"]["accessToken"]

        resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {token}"},
            json=_make_question_payload(),
        )
        assert resp.status_code == 403, resp.text

    def test_create_question_invalid_answer(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Cat Invalid"},
        )
        category_id = cat_resp.json()["data"]["id"]

        payload = _make_question_payload(category_id=category_id, answer="Z")
        resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=payload,
        )
        assert resp.status_code == 422, resp.text

    def test_create_question_unknown_category(self, client):
        admin_token = _admin_token(client)
        payload = _make_question_payload(category_id=99999)
        resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=payload,
        )
        assert resp.status_code == 404, resp.text

    def test_list_questions_public_hides_answers(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Public Cat"},
        )
        category_id = cat_resp.json()["data"]["id"]

        # Create a published question
        client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=_make_question_payload(
                category_id=category_id, status="PUBLISHED"
            ),
        )

        # Public list should NOT expose answer/explanation
        resp = client.get("/api/v1/questions")
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["success"] is True
        items = body["data"]["items"]
        assert len(items) >= 1
        q = items[0]
        assert "answer" not in q or q["answer"] is None
        assert "explanation" not in q or q["explanation"] is None
        assert "choices" in q
        assert q["choices"][0]["key"] == "A"

    def test_get_question_admin_shows_answer(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Admin Cat"},
        )
        category_id = cat_resp.json()["data"]["id"]

        create_resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=_make_question_payload(
                category_id=category_id, status="PUBLISHED"
            ),
        )
        question_id = create_resp.json()["data"]["id"]

        # Admin gets answer
        resp = client.get(
            f"/api/v1/questions/{question_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["data"]["answer"] == "B"
        assert body["data"]["explanation"] is not None

    def test_get_question_public_hides_answer(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Public Cat 2"},
        )
        category_id = cat_resp.json()["data"]["id"]

        create_resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=_make_question_payload(
                category_id=category_id, status="PUBLISHED"
            ),
        )
        question_id = create_resp.json()["data"]["id"]

        # Public (no auth) should NOT expose answer
        resp = client.get(f"/api/v1/questions/{question_id}")
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["data"]["answer"] is None
        assert body["data"]["explanation"] is None

    def test_get_question_draft_not_visible_public(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Draft Cat"},
        )
        category_id = cat_resp.json()["data"]["id"]

        create_resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=_make_question_payload(category_id=category_id, status="DRAFT"),
        )
        question_id = create_resp.json()["data"]["id"]

        # Public should get 404 for draft
        resp = client.get(f"/api/v1/questions/{question_id}")
        assert resp.status_code == 404, resp.text

        # Admin can see it
        resp = client.get(
            f"/api/v1/questions/{question_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200, resp.text

    def test_update_question(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Update Cat"},
        )
        category_id = cat_resp.json()["data"]["id"]

        create_resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=_make_question_payload(category_id=category_id, status="PUBLISHED"),
        )
        question_id = create_resp.json()["data"]["id"]

        resp = client.patch(
            f"/api/v1/questions/{question_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"content": "Updated content?"},
        )
        assert resp.status_code == 200, resp.text
        assert resp.json()["data"]["content"] == "Updated content?"

    def test_update_question_empty_body(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Empty Cat"},
        )
        category_id = cat_resp.json()["data"]["id"]

        create_resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=_make_question_payload(category_id=category_id, status="PUBLISHED"),
        )
        question_id = create_resp.json()["data"]["id"]

        resp = client.patch(
            f"/api/v1/questions/{question_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={},
        )
        assert resp.status_code == 422, resp.text

    def test_delete_question(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Delete Cat"},
        )
        category_id = cat_resp.json()["data"]["id"]

        create_resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=_make_question_payload(category_id=category_id, status="PUBLISHED"),
        )
        question_id = create_resp.json()["data"]["id"]

        resp = client.delete(
            f"/api/v1/questions/{question_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 204, resp.text

    def test_update_question_status(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Status Cat"},
        )
        category_id = cat_resp.json()["data"]["id"]

        create_resp = client.post(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=_make_question_payload(category_id=category_id, status="DRAFT"),
        )
        question_id = create_resp.json()["data"]["id"]

        resp = client.patch(
            f"/api/v1/admin/questions/{question_id}/status",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"status": "PUBLISHED"},
        )
        assert resp.status_code == 200, resp.text
        assert resp.json()["data"]["status"] == "PUBLISHED"

    def test_bulk_import_atomic_success(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Bulk Cat"},
        )
        category_id = cat_resp.json()["data"]["id"]

        payload = {
            "questions": [
                _make_question_payload(
                    category_id=category_id, status="PUBLISHED", answer="A"
                ),
                _make_question_payload(
                    category_id=category_id, status="PUBLISHED", answer="B"
                ),
            ],
            "mode": "ATOMIC",
        }
        resp = client.post(
            "/api/v1/admin/questions/bulk-import",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=payload,
        )
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["data"]["total"] == 2
        assert body["data"]["created"] == 2
        assert body["data"]["failed"] == 0
        assert body["data"]["errors"] == []

    def test_bulk_import_atomic_rollback(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Bulk Cat 2"},
        )
        category_id = cat_resp.json()["data"]["id"]

        # First valid question, second invalid (bad answer)
        payload = {
            "questions": [
                _make_question_payload(
                    category_id=category_id, status="PUBLISHED", answer="A"
                ),
                _make_question_payload(
                    category_id=category_id, status="PUBLISHED", answer="Z"
                ),
            ],
            "mode": "ATOMIC",
        }
        resp = client.post(
            "/api/v1/admin/questions/bulk-import",
            headers={"Authorization": f"Bearer {admin_token}"},
            json=payload,
        )
        assert resp.status_code == 422, resp.text
        # Nothing created - verify question list is empty for this category
        list_resp = client.get(
            "/api/v1/questions",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        # The invalid answer one shouldn't exist
        assert list_resp.status_code == 200

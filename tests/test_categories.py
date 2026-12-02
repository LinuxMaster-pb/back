"""Integration tests for the categories API."""

from app.main import app


def _admin_token(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "admin_cat",
            "email": "admin_cat@example.com",
            "password": "SecurePassword123!",
        },
    )
    # Make the user an admin via direct DB is complex; instead create an admin
    # seed through service. For tests, we register a user and promote via direct DB.
    from app.database import SessionLocal
    from app.models.user import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == "admin_cat").first()
        if user:
            user.role = "ADMIN"
            db.commit()
    finally:
        db.close()

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"identifier": "admin_cat", "password": "SecurePassword123!"},
    )
    return login_resp.json()["data"]["accessToken"]


def _user_token(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "reg_cat",
            "email": "reg_cat@example.com",
            "password": "SecurePassword123!",
        },
    )
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"identifier": "reg_cat", "password": "SecurePassword123!"},
    )
    return login_resp.json()["data"]["accessToken"]


class TestCategories:
    def test_list_categories_public(self, client):
        # Create a category as admin
        admin_token = _admin_token(client)
        client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "01. 리눅스 일반"},
        )

        # Public list
        resp = client.get("/api/v1/categories")
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["success"] is True
        assert len(body["data"]["items"]) >= 1
        assert body["data"]["items"][0]["name"] == "01. 리눅스 일반"
        assert "pagination" in body["data"]

    def test_create_category_admin(self, client):
        admin_token = _admin_token(client)
        resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "02. 리눅스 사용자 관리"},
        )
        assert resp.status_code == 201, resp.text
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["name"] == "02. 리눅스 사용자 관리"

    def test_create_category_non_admin_forbidden(self, client):
        user_token = _user_token(client)
        resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {user_token}"},
            json={"name": "Forbidden Category"},
        )
        assert resp.status_code == 403, resp.text

    def test_create_category_duplicate(self, client):
        admin_token = _admin_token(client)
        client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Duplicate Cat"},
        )
        resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Duplicate Cat"},
        )
        assert resp.status_code == 409, resp.text
        assert resp.json()["error"]["code"] == "CATEGORY_ALREADY_EXISTS"

    def test_get_category(self, client):
        admin_token = _admin_token(client)
        create_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Get Me Category"},
        )
        cat_id = create_resp.json()["data"]["id"]

        resp = client.get(f"/api/v1/categories/{cat_id}")
        assert resp.status_code == 200, resp.text
        assert resp.json()["data"]["name"] == "Get Me Category"

    def test_get_category_not_found(self, client):
        resp = client.get("/api/v1/categories/99999")
        assert resp.status_code == 404, resp.text
        assert resp.json()["error"]["code"] == "CATEGORY_NOT_FOUND"

    def test_update_category_admin(self, client):
        admin_token = _admin_token(client)
        create_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Old Name"},
        )
        cat_id = create_resp.json()["data"]["id"]

        resp = client.patch(
            f"/api/v1/categories/{cat_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "New Name"},
        )
        assert resp.status_code == 200, resp.text
        assert resp.json()["data"]["name"] == "New Name"

    def test_update_category_duplicate_name(self, client):
        admin_token = _admin_token(client)
        r1 = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Cat A"},
        )
        r2 = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Cat B"},
        )
        cat_b_id = r2.json()["data"]["id"]

        resp = client.patch(
            f"/api/v1/categories/{cat_b_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Cat A"},
        )
        assert resp.status_code == 409, resp.text
        assert resp.json()["error"]["code"] == "CATEGORY_NAME_ALREADY_EXISTS"

    def test_delete_category_in_use(self, client):
        admin_token = _admin_token(client)
        # Create category + question
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "In Use Category"},
        )
        cat_id = cat_resp.json()["data"]["id"]

        # Add a question via direct DB to avoid needing question endpoint yet
        from app.database import SessionLocal
        from app.models.category import Category
        from app.models.question import Question
        import json as _json

        db = SessionLocal()
        try:
            cat = db.query(Category).filter(Category.id == cat_id).first()
            q = Question(
                category_id=cat.id,
                content="Test question?",
                choices=_json.dumps([{"key": "A", "text": "Yes"}, {"key": "B", "text": "No"}]),
                answer="A",
                difficulty="NORMAL",
                status="PUBLISHED",
            )
            db.add(q)
            db.commit()
        finally:
            db.close()

        resp = client.delete(
            f"/api/v1/categories/{cat_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 409, resp.text
        assert resp.json()["error"]["code"] == "CATEGORY_IN_USE"

    def test_delete_category_success(self, client):
        admin_token = _admin_token(client)
        cat_resp = client.post(
            "/api/v1/categories",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={"name": "Deletable Category"},
        )
        cat_id = cat_resp.json()["data"]["id"]

        resp = client.delete(
            f"/api/v1/categories/{cat_id}",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 204, resp.text

        # Verify it's gone
        resp = client.get(f"/api/v1/categories/{cat_id}")
        assert resp.status_code == 404

    def test_pagination(self, client):
        admin_token = _admin_token(client)
        for i in range(5):
            client.post(
                "/api/v1/categories",
                headers={"Authorization": f"Bearer {admin_token}"},
                json={"name": f"Page Cat {i}"},
            )

        resp = client.get("/api/v1/categories?page=1&pageSize=2")
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["pagination"]["page"] == 1
        assert body["data"]["pagination"]["pageSize"] == 2
        assert body["data"]["pagination"]["totalItems"] >= 5
        assert body["data"]["pagination"]["hasNext"] is True

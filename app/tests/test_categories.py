import pytest
from uuid import uuid4

# Sample data fixture for category creation
@pytest.fixture
def sample_category_data(test_role):
    return {
        "category_name": "Engineering",
        "ssyk_code": "1234",
        "description": "Engineering category",
        "icon_name": "engineer-icon",
        "is_active": True,
    }

class TestCategoryRouter:
    def test_create_category(self, client, sample_category_data, test_role):
        response = client.post("/api/v1/categories/", json=sample_category_data)
        assert response.status_code == 201
        data = response.json()
        assert data["category_name"] == sample_category_data["category_name"]
        assert "category_id" in data

    def test_get_category(self, client, test_role, sample_category_data):
        create_resp = client.post("/api/v1/categories/", json=sample_category_data)
        cat_id = create_resp.json()["category_id"]
        
        resp = client.get(f"/api/v1/categories/{cat_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["category_id"] == cat_id
        assert data["category_name"] == sample_category_data["category_name"]

    def test_get_all_categories_paginated(self, client, test_role, sample_category_data):
        client.post("/api/v1/categories/", json=sample_category_data)
        resp = client.get("/api/v1/categories/")
        assert resp.status_code == 200
        data = resp.json()
        assert "categories" in data
        assert isinstance(data["categories"], list)
        assert data["total"] >= 1

    def test_get_all_categories_simple(self, client, test_role, sample_category_data):
        client.post("/api/v1/categories/", json=sample_category_data)
        resp = client.get("/api/v1/categories/all")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_active_categories(self, client, test_role, sample_category_data):
        client.post("/api/v1/categories/", json=sample_category_data)
        
        # Create an inactive one
        inactive_data = sample_category_data.copy()
        inactive_data["category_name"] = "Inactive Eng"
        inactive_data["is_active"] = False
        client.post("/api/v1/categories/", json=inactive_data)

        resp = client.get("/api/v1/categories/active")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        for cat in data:
            assert cat["is_active"] is True

    def test_get_category_by_name(self, client, test_role, sample_category_data):
        client.post("/api/v1/categories/", json=sample_category_data)
        
        name = sample_category_data["category_name"]
        resp = client.get(f"/api/v1/categories/name/{name}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["category_name"] == name

    def test_update_category(self, client, test_role, sample_category_data):
        create_resp = client.post("/api/v1/categories/", json=sample_category_data)
        cat_id = create_resp.json()["category_id"]
        
        update_data = {
            "category_name": "Updated Engineering"
        }
        resp = client.put(f"/api/v1/categories/{cat_id}", json=update_data)
        assert resp.status_code == 200
        data = resp.json()
        assert data["category_name"] == "Updated Engineering"

    def test_delete_category(self, client, test_role, sample_category_data):
        create_resp = client.post("/api/v1/categories/", json=sample_category_data)
        cat_id = create_resp.json()["category_id"]
        
        resp = client.delete(f"/api/v1/categories/{cat_id}")
        assert resp.status_code == 200

        # Verify it's deactivated, assuming delete means deactivate here
        # or that it's just removed. Let's fetch it again and see.
        fetch_resp = client.get(f"/api/v1/categories/{cat_id}")
        if fetch_resp.status_code == 200:
            assert fetch_resp.json()["is_active"] is False
        else:
            assert fetch_resp.status_code == 404

import pytest
from uuid import uuid4

# Sample data fixture for location creation
@pytest.fixture
def sample_location_data(test_role):
    return {
        "location_name": "Stockholm Office",
        "address": "Kungsgatan 1",
        "city": "Stockholm",
        "postal_code": "111 43",
        "is_active": True,
    }

class TestLocationRouter:
    def test_create_location(self, client, sample_location_data, test_role):
        response = client.post("/api/v1/locations/", json=sample_location_data)
        assert response.status_code == 201
        data = response.json()
        assert data["location_name"] == sample_location_data["location_name"]
        assert "location_id" in data

    def test_get_location(self, client, test_role, sample_location_data):
        create_resp = client.post("/api/v1/locations/", json=sample_location_data)
        loc_id = create_resp.json()["location_id"]
        resp = client.get(f"/api/v1/locations/{loc_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["location_id"] == loc_id
        assert data["location_name"] == sample_location_data["location_name"]

    def test_get_all_locations(self, client, test_role, sample_location_data):
        client.post("/api/v1/locations/", json=sample_location_data)
        resp = client.get("/api/v1/locations/")
        assert resp.status_code == 200
        data = resp.json()
        assert "locations" in data
        assert isinstance(data["locations"], list)
        assert data["total"] >= 1

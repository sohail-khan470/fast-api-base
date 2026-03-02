import pytest
from uuid import uuid4

@pytest.fixture
def sample_job_data(test_user):
    return {
        "reference_number": f"REF-{uuid4().hex[:8]}",
        "recruiter_id": str(test_user.user_id),
        "title": "Senior Software Engineer",
        "ad_text": "We are looking for a senior software engineer...",
        "requirement_profile": "Python, FastAPI, React",
        "is_open_candidate_bank": False,
        "status": "draft"
    }

class TestJobPostingRouter:
    def test_create_job_posting(self, client, sample_job_data):
        response = client.post("/api/v1/job-postings/", json=sample_job_data)
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == sample_job_data["title"]
        assert "job_id" in data

    def test_get_job_posting(self, client, sample_job_data):
        create_resp = client.post("/api/v1/job-postings/", json=sample_job_data)
        job_id = create_resp.json()["job_id"]
        
        resp = client.get(f"/api/v1/job-postings/{job_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["job_id"] == job_id
        assert data["title"] == sample_job_data["title"]

    def test_get_job_posting_by_reference(self, client, sample_job_data):
        client.post("/api/v1/job-postings/", json=sample_job_data)
        ref = sample_job_data["reference_number"]
        
        resp = client.get(f"/api/v1/job-postings/reference/{ref}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["reference_number"] == ref

    def test_get_all_job_postings(self, client, sample_job_data):
        client.post("/api/v1/job-postings/", json=sample_job_data)
        resp = client.get("/api/v1/job-postings/")
        assert resp.status_code == 200
        data = resp.json()
        assert "job_postings" in data
        assert isinstance(data["job_postings"], list)
        assert data["total"] >= 1

    def test_get_all_job_postings_simple(self, client, sample_job_data):
        client.post("/api/v1/job-postings/", json=sample_job_data)
        resp = client.get("/api/v1/job-postings/all")
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, list)
        assert len(data) >= 1

    def test_get_job_postings_by_recruiter(self, client, sample_job_data):
        client.post("/api/v1/job-postings/", json=sample_job_data)
        recruiter_id = sample_job_data["recruiter_id"]
        
        resp = client.get(f"/api/v1/job-postings/recruiter/{recruiter_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert "job_postings" in data
        assert data["total"] >= 1
        assert data["job_postings"][0]["recruiter_id"] == recruiter_id

    def test_update_job_posting(self, client, sample_job_data):
        create_resp = client.post("/api/v1/job-postings/", json=sample_job_data)
        job_id = create_resp.json()["job_id"]
        
        update_data = {
            "title": "Lead Software Engineer",
            "status": "published"
        }
        resp = client.put(f"/api/v1/job-postings/{job_id}", json=update_data)
        assert resp.status_code == 200
        data = resp.json()
        assert data["title"] == "Lead Software Engineer"
        assert data["status"] == "published"

    def test_delete_job_posting(self, client, sample_job_data):
        create_resp = client.post("/api/v1/job-postings/", json=sample_job_data)
        job_id = create_resp.json()["job_id"]
        
        # Soft delete
        resp = client.delete(f"/api/v1/job-postings/{job_id}")
        assert resp.status_code == 200

        # Should be excluded by default
        list_resp = client.get("/api/v1/job-postings/")
        assert len([j for j in list_resp.json()["job_postings"] if j["job_id"] == job_id]) == 0

        # Should be included if explicitly requested
        list_deleted = client.get("/api/v1/job-postings/?include_deleted=true")
        assert len([j for j in list_deleted.json()["job_postings"] if j["job_id"] == job_id]) == 1

    def test_hard_delete_job_posting(self, client, sample_job_data):
        create_resp = client.post("/api/v1/job-postings/", json=sample_job_data)
        job_id = create_resp.json()["job_id"]
        
        resp = client.delete(f"/api/v1/job-postings/{job_id}/hard")
        assert resp.status_code == 204

        # Verify it's gone
        fetch_resp = client.get(f"/api/v1/job-postings/{job_id}")
        assert fetch_resp.status_code == 404

def sample_job():
    return {
        "url": "https://www.linkedin.com/jobs/view/123",
        "title": "Senior Platform Engineer",
        "company": "Example Bank",
        "location": "United Kingdom remote",
        "description": "Build cloud platforms with Kubernetes, Terraform, GCP, GitOps and observability for financial services.",
        "employment_type": "contract outside IR35",
        "remote_status": "remote",
        "salary_or_rate": "£750/day",
    }


def test_create_score_list_and_approve(client):
    response = client.post("/api/jobs", json=sample_job())
    assert response.status_code == 201
    job = response.json()
    assert job["score"] >= 50
    assert client.get("/api/jobs?min_score=50").json()[0]["id"] == job["id"]
    approved = client.patch(f"/api/jobs/{job['id']}/status", json={"status": "approved"})
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"


def test_duplicate_is_rejected(client):
    assert client.post("/api/jobs", json=sample_job()).status_code == 201
    assert client.post("/api/jobs", json=sample_job()).status_code == 409


def test_dashboard_and_csv_import(client):
    csv_data = b"title,company,description,location\nCloud Architect,Example Co,Cloud architecture with AWS and Terraform,UK remote\n"
    response = client.post(
        "/jobs/import", files={"file": ("jobs.csv", csv_data, "text/csv")}, follow_redirects=False
    )
    assert response.status_code == 303
    page = client.get("/")
    assert page.status_code == 200
    assert "Cloud Architect" in page.text

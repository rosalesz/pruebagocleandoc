import pytest
from fastapi.testclient import TestClient
from io import BytesIO
from app.main import app
import uuid

client = TestClient(app)

@pytest.fixture
def auth_token():
    """Crea usuario y retorna token"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": f"upload-test-{uuid.uuid4()}@example.com",
            "password": "SecurePass123!",
            "company_name": "Test Company"
        }
    )
    return response.json()["access_token"]

@pytest.fixture
def project_id(auth_token):
    """Crea proyecto para testing"""
    response = client.post(
        "/api/v1/projects/",
        json={"name": "Upload Test Project"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    return response.json()["id"]

def test_upload_csv_file(auth_token, project_id):
    """Prueba upload de archivo CSV"""
    csv_content = "name,email,age\nJohn,john@example.com,30\nJane,jane@example.com,28"
    
    response = client.post(
        "/api/v1/processing/start",
        data={"project_id": project_id},
        files={"file": ("test.csv", BytesIO(csv_content.encode()), "text/csv")},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "job_id" in data
    assert data["status"] == "STARTED"

def test_upload_with_invalid_format(auth_token, project_id):
    """Prueba upload con formato inválido"""
    content = "random content"
    
    response = client.post(
        "/api/v1/processing/start",
        data={"project_id": project_id},
        files={"file": ("test.txt", BytesIO(content.encode()), "text/plain")},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    # Debería fallar en validación de formato
    assert response.status_code in [400, 422]

def test_upload_oversized_file(auth_token, project_id):
    """Prueba upload de archivo muy grande"""
    # Simular archivo de 150MB (mayor que límite de 100MB para STARTER)
    large_content = "x" * (150 * 1024 * 1024)
    
    response = client.post(
        "/api/v1/processing/start",
        data={"project_id": project_id},
        files={"file": ("large.csv", BytesIO(large_content.encode()), "text/csv")},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 400
    assert "excede límite" in response.json()["detail"]

def test_upload_to_nonexistent_project(auth_token):
    """Prueba upload a proyecto que no existe"""
    csv_content = "name,email\nJohn,john@example.com"
    
    response = client.post(
        "/api/v1/processing/start",
        data={"project_id": "nonexistent-id"},
        files={"file": ("test.csv", BytesIO(csv_content.encode()), "text/csv")},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 404

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.auth.jwt_handler import JWTHandler

client = TestClient(app)

@pytest.fixture
def auth_token():
    """Fixture con token de autenticación"""
    # Registrar usuario
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "process@example.com",
            "password": "securepass123",
            "company_name": "Test Company"
        }
    )
    
    # Login
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "process@example.com",
            "password": "securepass123"
        }
    )
    
    return response.json()["access_token"]

@pytest.fixture
def project_id(auth_token):
    """Fixture con proyecto creado"""
    response = client.post(
        "/api/v1/projects/",
        json={"name": "Test Project", "description": "Test"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    return response.json()["id"]

def test_list_projects(auth_token):
    """Prueba listar proyectos"""
    response = client.get(
        "/api/v1/projects/",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_project(auth_token):
    """Prueba crear proyecto"""
    response = client.post(
        "/api/v1/projects/",
        json={
            "name": "New Project",
            "description": "Test project"
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "New Project"
    assert "id" in data

def test_get_project(auth_token, project_id):
    """Prueba obtener proyecto"""
    response = client.get(
        f"/api/v1/projects/{project_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    assert response.json()["id"] == project_id

def test_unauthorized_access():
    """Prueba acceso sin token"""
    response = client.get("/api/v1/projects/")
    
    assert response.status_code == 403

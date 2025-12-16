import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.main import app
from app.database import SessionLocal
import uuid

client = TestClient(app)

@pytest.fixture
def auth_token():
    """Crea usuario y retorna token"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": f"test-{uuid.uuid4()}@example.com",
            "password": "SecurePass123!",
            "company_name": "Test Company"
        }
    )
    assert response.status_code == 200
    return response.json()["access_token"]

def test_full_user_flow(auth_token):
    """Prueba flujo completo: crear proyecto → listar → obtener"""
    
    # Crear proyecto
    response = client.post(
        "/api/v1/projects/",
        json={"name": "Integration Test Project"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    project = response.json()
    project_id = project["id"]
    
    # Listar proyectos
    response = client.get(
        "/api/v1/projects/",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    projects = response.json()
    assert any(p["id"] == project_id for p in projects)
    
    # Obtener proyecto específico
    response = client.get(
        f"/api/v1/projects/{project_id}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Integration Test Project"
    
    # Actualizar proyecto
    response = client.put(
        f"/api/v1/projects/{project_id}",
        json={"name": "Updated Project Name"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Project Name"

def test_unauthorized_access_without_token():
    """Prueba que endpoints requieren autenticación"""
    response = client.get("/api/v1/projects/")
    assert response.status_code == 403

def test_refresh_token_flow(auth_token):
    """Prueba refresh token"""
    # Login para obtener refresh token
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": f"refresh-test-{uuid.uuid4()}@example.com",
            "password": "SecurePass123!",
            "company_name": "Test Company"
        }
    )
    refresh_token = response.json()["refresh_token"]
    
    # Usar refresh token
    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    
    assert response.status_code == 200
    new_token = response.json()["access_token"]
    assert new_token is not None
    assert new_token != auth_token

def test_invalid_refresh_token():
    """Prueba refresh token inválido"""
    response = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid-token"}
    )
    
    assert response.status_code == 401

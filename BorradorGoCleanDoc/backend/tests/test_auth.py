import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.main import app
from app.database import get_db, SessionLocal
from app.models.user import User
from app.auth.jwt_handler import JWTHandler

client = TestClient(app)

@pytest.fixture
def db():
    """Fixture para DB de prueba"""
    return SessionLocal()

def test_register_user(db: Session):
    """Prueba registro de usuario"""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "test@example.com",
            "password": "securepass123",
            "company_name": "Test Company",
            "full_name": "Test User"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"

def test_login_user(db: Session):
    """Prueba login de usuario"""
    # Primero registrar
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "login@example.com",
            "password": "securepass123",
            "company_name": "Test Company"
        }
    )
    
    # Luego login
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "login@example.com",
            "password": "securepass123"
        }
    )
    
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_invalid_password():
    """Prueba login con contraseña inválida"""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "invalid@example.com",
            "password": "securepass123",
            "company_name": "Test Company"
        }
    )
    
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "invalid@example.com",
            "password": "wrongpassword"
        }
    )
    
    assert response.status_code == 401

def test_jwt_token_creation():
    """Prueba creación de JWT"""
    token = JWTHandler.create_access_token(data={"sub": "test-user"})
    
    assert token is not None
    payload = JWTHandler.decode_token(token)
    assert payload is not None
    assert payload.get("sub") == "test-user"

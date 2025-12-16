from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
import uuid

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserRegister, UserLogin, TokenResponse, UserResponse
from app.auth.jwt_handler import JWTHandler
from app.auth.oauth2 import get_current_user

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """Registra un nuevo usuario"""
    
    # Verificar si email ya existe
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email ya registrado"
        )
    
    # Crear usuario
    user = User(
        id=str(uuid.uuid4()),
        email=user_data.email,
        hashed_password=JWTHandler.hash_password(user_data.password),
        company_name=user_data.company_name,
        full_name=user_data.full_name,
        is_verified=True  # En producción, requerir verificación de email
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Generar tokens
    access_token = JWTHandler.create_access_token(
        data={"sub": user.id},
        expires_delta=timedelta(minutes=30)
    )
    refresh_token = JWTHandler.create_refresh_token(data={"sub": user.id})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=30 * 60  # segundos
    )

@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Autentica usuario y retorna tokens"""
    
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user or not JWTHandler.verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña inválido"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario inactivo"
        )
    
    # Generar tokens
    access_token = JWTHandler.create_access_token(
        data={"sub": user.id},
        expires_delta=timedelta(minutes=30)
    )
    refresh_token = JWTHandler.create_refresh_token(data={"sub": user.id})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=30 * 60
    )

@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    """Refresca el token de acceso"""
    
    payload = JWTHandler.decode_token(refresh_token)
    
    if payload is None or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token inválido"
        )
    
    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no válido"
        )
    
    # Generar nuevo access token
    access_token = JWTHandler.create_access_token(
        data={"sub": user.id},
        expires_delta=timedelta(minutes=30)
    )
    new_refresh_token = JWTHandler.create_refresh_token(data={"sub": user.id})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=30 * 60
    )

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Retorna el perfil del usuario autenticado"""
    return current_user

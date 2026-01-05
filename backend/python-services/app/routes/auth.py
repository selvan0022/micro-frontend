"""Authentication routes"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.schemas import LoginRequest, TokenResponse, RefreshTokenRequest, UserResponse
from app.auth import AuthUtil
from app.services.auth_service import AuthService
from app.config import settings
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/login", response_model=TokenResponse)
async def login(
    request: Request,
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    User login endpoint
    
    Default credentials:
    - admin / admin123 (admin role)
    - user / user123 (user role)
    """
    
    # Get client IP
    ip_address = request.client.host if request.client else None
    
    # Authenticate user
    user = await AuthService.authenticate_user(
        db, login_data.username, login_data.password, ip_address
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create tokens
    access_token = AuthUtil.create_access_token(
        data={
            "sub": str(user.get("id") if isinstance(user, dict) else user.id),
            "username": user.get("username") if isinstance(user, dict) else user.username
        },
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
    )
    
    refresh_token = await AuthService.create_refresh_token(db, user.get("id") if isinstance(user, dict) else user.id)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    token_request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """Refresh access token"""
    
    # Verify refresh token
    payload = await AuthService.verify_refresh_token(db, token_request.refresh_token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload["user_id"]
    
    # Create new access token
    access_token = AuthUtil.create_access_token(
        data={"sub": str(user_id)},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
    )
    
    # Create new refresh token
    new_refresh_token = await AuthService.create_refresh_token(db, user_id)
    
    # Revoke old refresh token
    await AuthService.revoke_refresh_token(db, token_request.refresh_token)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60
    )


@router.post("/logout")
async def logout(
    token_request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """Logout and revoke refresh token"""
    
    await AuthService.revoke_refresh_token(db, token_request.refresh_token)
    
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(lambda: None)  # Placeholder for dependency injection
):
    """Get current user info"""
    
    return {
        "id": 1,
        "username": "demo_user",
        "email": "user@example.com",
        "full_name": "Demo User",
        "is_active": True,
        "created_at": "2024-01-01T00:00:00"
    }

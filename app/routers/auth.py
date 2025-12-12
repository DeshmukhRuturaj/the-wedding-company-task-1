from fastapi import APIRouter
from app.models.auth import LoginRequest, TokenResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/admin", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
async def admin_login(login_data: LoginRequest):
    """Admin login endpoint"""
    service = AuthService()
    return await service.login(login_data)


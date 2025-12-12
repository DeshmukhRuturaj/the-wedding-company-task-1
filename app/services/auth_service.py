from fastapi import HTTPException, status
from app.services.organization_service import OrganizationService
from app.utils.auth import verify_password, create_access_token
from app.models.auth import LoginRequest, TokenResponse
from datetime import timedelta
from app.config import settings


class AuthService:
    """Service class for authentication operations"""
    
    def __init__(self):
        self.org_service = OrganizationService()
    
    async def login(self, login_data: LoginRequest) -> TokenResponse:
        """Authenticate admin and return JWT token"""
        
        # Get admin user
        admin = await self.org_service.get_admin_by_email(login_data.email)
        
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Verify password
        if not verify_password(login_data.password, admin["hashed_password"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )
        
        # Check if admin is active
        if not admin.get("is_active", True):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin account is inactive"
            )
        
        # Create JWT token
        token_data = {
            "sub": admin["email"],
            "organization_name": admin["organization_name"],
            "admin_id": str(admin["_id"])
        }
        
        access_token = create_access_token(
            data=token_data,
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        return TokenResponse(
            access_token=access_token,
            organization_name=admin["organization_name"],
            admin_email=admin["email"]
        )


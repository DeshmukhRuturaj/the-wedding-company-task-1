from pydantic import BaseModel, EmailStr


class LoginRequest(BaseModel):
    """Schema for admin login"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Schema for JWT token response"""
    access_token: str
    token_type: str = "bearer"
    organization_name: str
    admin_email: str


class TokenData(BaseModel):
    """Data stored in JWT token"""
    email: str
    organization_name: str
    admin_id: str


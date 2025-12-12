from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr


class Organization(BaseModel):
    """Organization model for Master Database"""
    organization_name: str
    collection_name: str  # e.g., "org_<organization_name>"
    admin_email: EmailStr
    admin_user_id: Optional[str] = None
    created_at: datetime = datetime.utcnow()
    updated_at: datetime = datetime.utcnow()
    is_active: bool = True


class OrganizationCreate(BaseModel):
    """Schema for creating an organization"""
    organization_name: str
    email: EmailStr
    password: str


class OrganizationUpdate(BaseModel):
    """Schema for updating an organization"""
    organization_name: Optional[str] = None  # Will be set from query param
    new_organization_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None


class OrganizationResponse(BaseModel):
    """Schema for organization response"""
    organization_name: str
    collection_name: str
    admin_email: EmailStr
    created_at: datetime
    is_active: bool


class AdminUser(BaseModel):
    """Admin user model"""
    email: EmailStr
    hashed_password: str
    organization_name: str
    organization_id: Optional[str] = None
    created_at: datetime = datetime.utcnow()
    is_active: bool = True


from fastapi import APIRouter, Depends, HTTPException, status, Request
from app.models.organization import (
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse
)
from app.models.auth import TokenData
from app.services.organization_service import OrganizationService

router = APIRouter(prefix="/org", tags=["Organization"])


def get_current_admin(request: Request) -> TokenData:
    """Dependency to get current authenticated admin from request state"""
    if not hasattr(request.state, "current_admin"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return request.state.current_admin


@router.post("/create", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(org_data: OrganizationCreate):
    """Create a new organization"""
    service = OrganizationService()
    return await service.create_organization(org_data)


@router.get("/get", response_model=OrganizationResponse)
async def get_organization(organization_name: str):
    """Get organization by name"""
    service = OrganizationService()
    return await service.get_organization(organization_name)


@router.put("/update", response_model=OrganizationResponse)
async def update_organization(
    organization_name: str,
    update_data: OrganizationUpdate,
    current_admin: TokenData = Depends(get_current_admin)
):
    """Update organization (requires authentication)
    
    Args:
        organization_name: Current organization name (query parameter)
        update_data: Update fields (new_organization_name, email, password)
    """
    service = OrganizationService()
    # Set the current organization name in update_data
    update_data.organization_name = organization_name
    return await service.update_organization(
        organization_name,
        update_data,
        current_admin.email
    )


@router.delete("/delete")
async def delete_organization(
    organization_name: str,
    current_admin: TokenData = Depends(get_current_admin)
):
    """Delete organization (requires authentication)"""
    service = OrganizationService()
    return await service.delete_organization(organization_name, current_admin.email)


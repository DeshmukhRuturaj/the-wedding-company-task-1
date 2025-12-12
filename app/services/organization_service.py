from typing import Optional
from datetime import datetime
from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.models.organization import (
    Organization,
    OrganizationCreate,
    OrganizationUpdate,
    OrganizationResponse,
    AdminUser
)
from app.utils.database import (
    get_master_db,
    create_organization_collection,
    get_organization_collection,
    delete_organization_collection,
    migrate_collection_data,
    collection_exists
)
from app.utils.auth import get_password_hash, verify_password


class OrganizationService:
    """Service class for organization management operations"""
    
    def __init__(self):
        self.master_db = get_master_db()
        self.organizations_collection = self.master_db["organizations"]
        self.admin_users_collection = self.master_db["admin_users"]
    
    def _get_collection_name(self, organization_name: str) -> str:
        """Generate collection name from organization name"""
        return f"org_{organization_name.lower().replace(' ', '_')}"
    
    async def organization_exists(self, organization_name: str) -> bool:
        """Check if an organization already exists"""
        org = await self.organizations_collection.find_one(
            {"organization_name": organization_name}
        )
        return org is not None
    
    async def create_organization(self, org_data: OrganizationCreate) -> OrganizationResponse:
        """Create a new organization with admin user"""
        
        # Validate organization name doesn't exist
        if await self.organization_exists(org_data.organization_name):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Organization '{org_data.organization_name}' already exists"
            )
        
        # Check if admin email already exists
        existing_admin = await self.admin_users_collection.find_one(
            {"email": org_data.email}
        )
        if existing_admin:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Admin email '{org_data.email}' is already registered"
            )
        
        # Generate collection name
        collection_name = self._get_collection_name(org_data.organization_name)
        
        # Hash password
        hashed_password = get_password_hash(org_data.password)
        
        # Create admin user
        admin_user = AdminUser(
            email=org_data.email,
            hashed_password=hashed_password,
            organization_name=org_data.organization_name
        )
        
        # Insert admin user
        admin_result = await self.admin_users_collection.insert_one(admin_user.dict())
        admin_id = str(admin_result.inserted_id)
        
        # Create organization document
        organization = Organization(
            organization_name=org_data.organization_name,
            collection_name=collection_name,
            admin_email=org_data.email,
            admin_user_id=admin_id
        )
        
        # Insert organization
        org_result = await self.organizations_collection.insert_one(organization.dict())
        
        # Update admin user with organization reference
        await self.admin_users_collection.update_one(
            {"_id": admin_result.inserted_id},
            {"$set": {"organization_id": str(org_result.inserted_id)}}
        )
        
        # Dynamically create organization collection
        await create_organization_collection(org_data.organization_name)
        
        # Return response
        return OrganizationResponse(
            organization_name=organization.organization_name,
            collection_name=organization.collection_name,
            admin_email=organization.admin_email,
            created_at=organization.created_at,
            is_active=organization.is_active
        )
    
    async def get_organization(self, organization_name: str) -> OrganizationResponse:
        """Get organization by name"""
        org = await self.organizations_collection.find_one(
            {"organization_name": organization_name}
        )
        
        if not org:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Organization '{organization_name}' not found"
            )
        
        return OrganizationResponse(**org)
    
    async def update_organization(
        self,
        organization_name: str,
        update_data: OrganizationUpdate,
        admin_email: str
    ) -> OrganizationResponse:
        """Update organization (with collection migration if name changes)"""
        
        # Get existing organization
        existing_org = await self.organizations_collection.find_one(
            {"organization_name": organization_name}
        )
        
        if not existing_org:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Organization '{organization_name}' not found"
            )
        
        # Verify admin email matches
        if existing_org["admin_email"] != admin_email:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the organization admin can update the organization"
            )
        
        update_fields = {}
        current_org_name = organization_name  # Track current org name (may change)
        
        # Handle organization name change
        if update_data.new_organization_name:
            new_name = update_data.new_organization_name
            
            # Check if new name already exists
            if await self.organization_exists(new_name):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Organization '{new_name}' already exists"
                )
            
            # Migrate collection data
            await migrate_collection_data(organization_name, new_name)
            
            # Update collection name
            new_collection_name = self._get_collection_name(new_name)
            update_fields["organization_name"] = new_name
            update_fields["collection_name"] = new_collection_name
            
            # Update admin user's organization name
            await self.admin_users_collection.update_one(
                {"organization_name": organization_name},
                {"$set": {"organization_name": new_name}}
            )
            
            # Update current org name for subsequent operations
            current_org_name = new_name
        
        # Handle email update
        if update_data.email:
            # Check if new email already exists (excluding current organization)
            existing_admin = await self.admin_users_collection.find_one(
                {"email": update_data.email, "organization_name": {"$ne": current_org_name}}
            )
            if existing_admin:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Email '{update_data.email}' is already registered"
                )
            
            update_fields["admin_email"] = update_data.email
            
            # Update admin user email
            await self.admin_users_collection.update_one(
                {"organization_name": current_org_name},
                {"$set": {"email": update_data.email}}
            )
        
        # Handle password update
        if update_data.password:
            hashed_password = get_password_hash(update_data.password)
            
            # Update admin user password
            await self.admin_users_collection.update_one(
                {"organization_name": current_org_name},
                {"$set": {"hashed_password": hashed_password}}
            )
        
        # Update timestamp
        update_fields["updated_at"] = datetime.utcnow()
        
        # Update organization
        if update_fields:
            await self.organizations_collection.update_one(
                {"organization_name": organization_name},
                {"$set": update_fields}
            )
        
        # Get updated organization (use current_org_name which may have been updated)
        return await self.get_organization(current_org_name)
    
    async def delete_organization(self, organization_name: str, admin_email: str) -> dict:
        """Delete organization and its collection"""
        
        # Get organization
        org = await self.organizations_collection.find_one(
            {"organization_name": organization_name}
        )
        
        if not org:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Organization '{organization_name}' not found"
            )
        
        # Verify admin email matches
        if org["admin_email"] != admin_email:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only the organization admin can delete the organization"
            )
        
        # Delete organization collection
        await delete_organization_collection(organization_name)
        
        # Delete admin user
        await self.admin_users_collection.delete_one(
            {"organization_name": organization_name}
        )
        
        # Delete organization from master DB
        await self.organizations_collection.delete_one(
            {"organization_name": organization_name}
        )
        
        return {
            "message": f"Organization '{organization_name}' deleted successfully",
            "organization_name": organization_name
        }
    
    async def get_admin_by_email(self, email: str) -> Optional[dict]:
        """Get admin user by email"""
        admin = await self.admin_users_collection.find_one({"email": email})
        return admin


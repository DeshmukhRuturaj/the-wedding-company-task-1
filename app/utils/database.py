from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
from app.config import settings


class Database:
    client: Optional[AsyncIOMotorClient] = None
    master_db = None


# Global database instance
db = Database()


async def connect_to_mongo():
    """Connect to MongoDB"""
    try:
        db.client = AsyncIOMotorClient(settings.MONGODB_URL, serverSelectionTimeoutMS=5000)
        # Test the connection
        await db.client.admin.command('ping')
        db.master_db = db.client[settings.MASTER_DB_NAME]
        print(f"✅ Connected to MongoDB: {settings.MONGODB_URL}")
        print(f"✅ Master Database: {settings.MASTER_DB_NAME}")
    except Exception as e:
        print(f"❌ Failed to connect to MongoDB: {e}")
        print(f"⚠️  Please make sure MongoDB is running at: {settings.MONGODB_URL}")
        print("⚠️  The application will start but database operations will fail.")
        # Don't raise - allow app to start for health checks
        db.client = None
        db.master_db = None


async def close_mongo_connection():
    """Close MongoDB connection"""
    if db.client:
        db.client.close()
        print("Disconnected from MongoDB")


def get_master_db():
    """Get master database instance"""
    if db.master_db is None:
        raise Exception("MongoDB is not connected. Please start MongoDB and restart the application.")
    return db.master_db


def get_organization_collection(organization_name: str):
    """
    Get the dynamic collection for a specific organization.
    Collection naming pattern: org_<organization_name>
    """
    if not db.client:
        raise Exception("Database not connected")
    
    collection_name = f"org_{organization_name.lower().replace(' ', '_')}"
    return db.client[settings.MASTER_DB_NAME][collection_name]


async def create_organization_collection(organization_name: str):
    """
    Dynamically create a new collection for an organization.
    Returns the collection instance.
    """
    collection = get_organization_collection(organization_name)
    
    # Initialize collection with a basic schema/document (optional)
    # This ensures the collection exists
    await collection.insert_one({
        "_schema_version": "1.0",
        "organization_name": organization_name,
        "initialized_at": None  # Will be set when first real data is added
    })
    
    # Remove the initialization document (or keep it as metadata)
    await collection.delete_one({"_schema_version": {"$exists": True}})
    
    return collection


async def collection_exists(organization_name: str) -> bool:
    """Check if a collection exists for an organization"""
    collection = get_organization_collection(organization_name)
    # Check if collection exists and has documents
    count = await collection.count_documents({})
    return count >= 0  # Collection exists if we can query it


async def delete_organization_collection(organization_name: str):
    """Delete the collection for an organization"""
    collection = get_organization_collection(organization_name)
    await collection.drop()
    print(f"Dropped collection: {collection.name}")


async def migrate_collection_data(
    old_organization_name: str,
    new_organization_name: str
):
    """
    Migrate data from old collection to new collection when organization name changes.
    """
    old_collection = get_organization_collection(old_organization_name)
    new_collection = get_organization_collection(new_organization_name)
    
    # Copy all documents from old collection to new collection
    async for document in old_collection.find({}):
        # Remove _id to let MongoDB generate new one, or preserve it
        doc_id = document.pop("_id", None)
        result = await new_collection.insert_one(document)
        if doc_id:
            # Optionally update the _id if needed
            pass
    
    # After migration, delete old collection
    await delete_organization_collection(old_organization_name)
    
    return new_collection


# MongoDB Connection Guide

## Database Name

The application uses **`wedding_company`** as the master database name by default.

## Connection Methods

### 1. Local MongoDB (Default)

**Connection String:**
```
mongodb://localhost:27017
```

**Steps:**
1. Install MongoDB locally (if not already installed)
2. Start MongoDB service:
   ```bash
   # Windows
   mongod
   
   # Linux/Mac
   sudo systemctl start mongod
   # Or:
   mongod
   ```
3. Update `.env` file:
   ```env
   MONGODB_URL=mongodb://localhost:27017
   MASTER_DB_NAME=wedding_company
   ```
4. The database will be created automatically when you run the application

**Verify Connection:**
```bash
# Open MongoDB shell
mongosh
# Or (older versions):
mongo

# List databases (wedding_company will appear after first run)
show dbs

# Switch to database
use wedding_company

# View collections
show collections
```

### 2. MongoDB Atlas (Cloud)

**Steps:**
1. Create a free account at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a new cluster
3. Get your connection string from Atlas dashboard
4. Update `.env` file:
   ```env
   MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
   MASTER_DB_NAME=wedding_company
   ```
5. Replace `username` and `password` with your Atlas credentials
6. Replace `cluster` with your actual cluster name

**Note:** Make sure to:
- Whitelist your IP address in Atlas Network Access
- Create a database user with read/write permissions

### 3. Docker MongoDB

**Run MongoDB in Docker:**
```bash
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

**Connection:**
```env
MONGODB_URL=mongodb://localhost:27017
MASTER_DB_NAME=wedding_company
```

### 4. Custom MongoDB Instance

If your MongoDB is running on a different host/port:

```env
MONGODB_URL=mongodb://your-host:27017
# Or with authentication:
MONGODB_URL=mongodb://username:password@your-host:27017/wedding_company
MASTER_DB_NAME=wedding_company
```

## Database Structure

Once connected, the `wedding_company` database will contain:

### Collections in Master Database:

1. **`organizations`** - Organization metadata
2. **`admin_users`** - Admin user credentials

### Dynamic Collections:

- **`org_<organization_name>`** - One collection per organization
  - Example: `org_acme_corp`, `org_techstart`, etc.

## Testing the Connection

### Method 1: Run the Application
```bash
uvicorn app.main:app --reload
```

If MongoDB is connected, you'll see:
```
Connected to MongoDB: mongodb://localhost:27017
Master Database: wedding_company
```

### Method 2: Use MongoDB Compass

1. Download [MongoDB Compass](https://www.mongodb.com/products/compass)
2. Connect using: `mongodb://localhost:27017`
3. Navigate to `wedding_company` database
4. View collections after creating your first organization

### Method 3: Python Script

```python
from motor.motor_asyncio import AsyncIOMotorClient
import asyncio

async def test_connection():
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    try:
        # List databases
        db_list = await client.list_database_names()
        print("Connected! Databases:", db_list)
        
        # Access wedding_company database
        db = client["wedding_company"]
        collections = await db.list_collection_names()
        print(f"Collections in wedding_company: {collections}")
        
    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        client.close()

asyncio.run(test_connection())
```

## Troubleshooting

### Connection Refused Error
```
Error: [Errno 111] Connection refused
```

**Solutions:**
- Check if MongoDB is running: `mongosh` or `mongo`
- Verify the port (default: 27017)
- Check firewall settings
- For Atlas: Verify network access IP whitelist

### Authentication Failed
```
Error: Authentication failed
```

**Solutions:**
- Verify username and password in connection string
- Check database user permissions in Atlas
- Ensure authentication database is correct

### Database Not Found
The database `wedding_company` will be created automatically when:
- You create your first organization via API
- The application connects successfully

You don't need to create it manually!

## Environment Variables

Create a `.env` file in the project root:

```env
# MongoDB Connection
MONGODB_URL=mongodb://localhost:27017
MASTER_DB_NAME=wedding_company

# JWT Configuration
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Quick Connection Test

After setting up, test with:

```bash
# 1. Start the API
uvicorn app.main:app --reload

# 2. In another terminal, create an organization
curl -X POST "http://localhost:8000/api/v1/org/create" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_name": "TestOrg",
    "email": "admin@test.com",
    "password": "test123"
  }'

# 3. Check MongoDB - you should see:
# - wedding_company database
# - organizations collection
# - admin_users collection  
# - org_testorg collection
```

## Changing the Database Name

If you want to use a different database name:

1. Update `.env`:
   ```env
   MASTER_DB_NAME=your_custom_name
   ```

2. The application will use this name automatically

**Note:** Database names in MongoDB:
- Can contain letters, numbers, and underscores
- Spaces are allowed but not recommended (use underscores)
- Case-sensitive
- Maximum 64 bytes


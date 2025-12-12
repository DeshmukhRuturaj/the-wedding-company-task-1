# How to Run the Project

## Quick Start (3 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start MongoDB
Make sure MongoDB is running on your system:
```bash
# Check if MongoDB is running
mongosh
# If it connects, MongoDB is running. Type 'exit' to leave.

# If not running, start it:
mongod
```

### Step 3: Run the Application
```bash
uvicorn app.main:app --reload
```

That's it! The API will be available at: **http://localhost:8000**

---

## Detailed Instructions

### Prerequisites Check

1. **Python 3.8+** ✅ (You have Python 3.13.5)
2. **MongoDB** - Need to verify
3. **pip** ✅ (You have pip 25.2)

### Step-by-Step Guide

#### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (web framework)
- Uvicorn (ASGI server)
- Motor (async MongoDB driver)
- JWT libraries
- Password hashing libraries
- And other dependencies

#### 2. Verify MongoDB Connection

**Option A: Local MongoDB**
```bash
# Test connection
mongosh
# Or (older versions):
mongo

# If it connects, you're good! Type 'exit'
```

**Option B: If MongoDB is not installed/running**
- Install MongoDB: https://www.mongodb.com/try/download/community
- Or use MongoDB Atlas (cloud): Update `.env` with Atlas connection string

#### 3. Verify Environment File

Make sure `.env` file exists in the project root with:
```env
MONGODB_URL=mongodb://localhost:27017
MASTER_DB_NAME=wedding_company
SECRET_KEY=wedding-company-secret-key-change-this-in-production-2024
```

#### 4. Start the Server

```bash
uvicorn app.main:app --reload
```

**Options:**
- `--reload` - Auto-reload on code changes (development)
- `--host 0.0.0.0` - Allow external connections
- `--port 8000` - Specify port (default: 8000)

**Full command with options:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 5. Verify It's Running

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
Connected to MongoDB: mongodb://localhost:27017
Master Database: wedding_company
INFO:     Application startup complete.
```

#### 6. Access the API

- **API Base URL:** http://localhost:8000
- **Interactive Docs (Swagger):** http://localhost:8000/docs
- **Alternative Docs (ReDoc):** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/health

---

## Testing the API

### Using the Browser
1. Go to: http://localhost:8000/docs
2. You'll see interactive API documentation
3. Click "Try it out" on any endpoint
4. Fill in the parameters and click "Execute"

### Using cURL

**Create an organization:**
```bash
curl -X POST "http://localhost:8000/api/v1/org/create" ^
  -H "Content-Type: application/json" ^
  -d "{\"organization_name\": \"TestOrg\", \"email\": \"admin@test.com\", \"password\": \"test123\"}"
```

**Login:**
```bash
curl -X POST "http://localhost:8000/api/v1/admin/login" ^
  -H "Content-Type: application/json" ^
  -d "{\"email\": \"admin@test.com\", \"password\": \"test123\"}"
```

### Using Python Script

Run the example script:
```bash
python example_usage.py
```

---

## Troubleshooting

### Error: "ModuleNotFoundError: No module named 'fastapi'"
**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### Error: "Connection refused" or MongoDB connection error
**Solution:** 
1. Check if MongoDB is running: `mongosh`
2. Verify `MONGODB_URL` in `.env` file
3. Start MongoDB: `mongod`

### Error: "Port 8000 already in use"
**Solution:** Use a different port
```bash
uvicorn app.main:app --reload --port 8001
```

### Error: "Could not connect to MongoDB"
**Solution:**
1. Verify MongoDB is installed and running
2. Check the connection string in `.env`
3. For MongoDB Atlas, verify network access and credentials

### Windows-specific Issues

**If `uvicorn` command not found:**
```bash
python -m uvicorn app.main:app --reload
```

**If `mongosh` not found:**
- MongoDB might not be in PATH
- Use full path: `C:\Program Files\MongoDB\Server\7.0\bin\mongosh.exe`
- Or install MongoDB Compass (GUI tool)

---

## Production Deployment

For production, use:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

**Important for production:**
- Change `SECRET_KEY` in `.env` to a strong random key
- Use environment variables or secure secret management
- Set up proper MongoDB authentication
- Use HTTPS
- Configure CORS properly
- Set up logging and monitoring

---

## Next Steps

1. ✅ Run the server
2. Visit http://localhost:8000/docs
3. Create your first organization
4. Test all endpoints
5. Read the [README.md](README.md) for API documentation


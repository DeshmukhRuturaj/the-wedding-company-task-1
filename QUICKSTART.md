# Quick Start Guide

## Prerequisites Check

- [ ] Python 3.8+ installed
- [ ] MongoDB installed and running
- [ ] pip installed

## 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Create a `.env` file in the project root:
```env
MONGODB_URL=mongodb://localhost:27017
MASTER_DB_NAME=wedding_company
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**Note:** The database `wedding_company` will be created automatically when you first run the application.

### 3. Start MongoDB
Make sure MongoDB is running:
```bash
# Windows (if installed as service, it should be running)
# Or start manually:
mongod

# Linux/Mac
sudo systemctl start mongod
# Or:
mongod
```

### 4. Start the API Server
```bash
uvicorn app.main:app --reload
```

### 5. Test the API

Open your browser and go to: `http://localhost:8000/docs`

Or use the example script:
```bash
python example_usage.py
```

## First API Call

**Create an organization:**
```bash
curl -X POST "http://localhost:8000/api/v1/org/create" \
  -H "Content-Type: application/json" \
  -d '{
    "organization_name": "MyCompany",
    "email": "admin@mycompany.com",
    "password": "password123"
  }'
```

**Login:**
```bash
curl -X POST "http://localhost:8000/api/v1/admin/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@mycompany.com",
    "password": "password123"
  }'
```

Copy the `access_token` from the response and use it in subsequent requests:
```bash
curl -X GET "http://localhost:8000/api/v1/org/get?organization_name=MyCompany" \
  -H "Authorization: Bearer <your_token_here>"
```

## Troubleshooting

**MongoDB Connection Error:**
- Check if MongoDB is running: `mongosh` or `mongo`
- Verify `MONGODB_URL` in `.env` is correct
- Check MongoDB logs for errors

**Port Already in Use:**
- Change the port: `uvicorn app.main:app --port 8001`
- Or stop the process using port 8000

**Import Errors:**
- Make sure you're in the project directory
- Activate virtual environment if using one
- Reinstall dependencies: `pip install -r requirements.txt`

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) for system design
- Review [DESIGN_NOTES.md](DESIGN_NOTES.md) for architecture decisions


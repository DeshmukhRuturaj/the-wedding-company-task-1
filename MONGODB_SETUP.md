# MongoDB Setup Guide

## The Issue

You're seeing "Internal Server Error" because **MongoDB is not running or not installed**.

## Quick Solutions

### Option 1: Install and Run MongoDB Locally (Recommended for Development)

1. **Download MongoDB Community Edition:**
   - Go to: https://www.mongodb.com/try/download/community
   - Select: Windows, MSI installer
   - Download and install

2. **Start MongoDB:**
   ```bash
   # MongoDB usually runs as a Windows service after installation
   # Check if it's running:
   # Open Services (services.msc) and look for "MongoDB"
   
   # Or start manually:
   "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe"
   ```

3. **Verify MongoDB is running:**
   - Open a new terminal
   - Try: `mongosh` (or `mongo` for older versions)
   - If it connects, MongoDB is running!

4. **Restart your FastAPI server:**
   ```bash
   python -m uvicorn app.main:app --reload
   ```

### Option 2: Use MongoDB Atlas (Cloud - Free Tier Available)

1. **Sign up for MongoDB Atlas:**
   - Go to: https://www.mongodb.com/cloud/atlas/register
   - Create a free account

2. **Create a Cluster:**
   - Click "Build a Database"
   - Choose FREE tier (M0)
   - Select a cloud provider and region
   - Create cluster (takes 3-5 minutes)

3. **Get Connection String:**
   - Click "Connect" on your cluster
   - Choose "Connect your application"
   - Copy the connection string
   - It looks like: `mongodb+srv://username:password@cluster.mongodb.net/`

4. **Update .env file:**
   ```env
   MONGODB_URL=mongodb+srv://your-username:your-password@cluster.mongodb.net/?retryWrites=true&w=majority
   MASTER_DB_NAME=wedding_company
   ```

5. **Configure Network Access:**
   - In Atlas, go to "Network Access"
   - Click "Add IP Address"
   - Click "Allow Access from Anywhere" (for development)
   - Or add your specific IP

6. **Create Database User:**
   - Go to "Database Access"
   - Click "Add New Database User"
   - Create username and password
   - Use these in your connection string

7. **Restart your FastAPI server**

### Option 3: Use Docker (If you have Docker installed)

```bash
# Run MongoDB in Docker
docker run -d -p 27017:27017 --name mongodb mongo:latest

# Verify it's running
docker ps

# Your .env should have:
# MONGODB_URL=mongodb://localhost:27017
```

## Verify Connection

After setting up MongoDB, restart your server and check:

1. **Server logs should show:**
   ```
   ✅ Connected to MongoDB: mongodb://localhost:27017
   ✅ Master Database: wedding_company
   ```

2. **Health check should work:**
   - Visit: http://localhost:8000/health
   - Should show: `{"status": "healthy", "mongodb": "connected"}`

3. **API Docs should work:**
   - Visit: http://localhost:8000/docs
   - Should load without errors

## Troubleshooting

### "Connection refused" Error
- MongoDB is not running
- Check Windows Services for MongoDB
- Or start manually: `mongod`

### "Authentication failed" Error (Atlas)
- Check username/password in connection string
- Verify database user exists in Atlas
- Check network access settings

### "Timeout" Error
- MongoDB might be starting (wait a minute)
- Check firewall settings
- Verify connection string is correct

## Quick Test

Once MongoDB is running, test with:

```bash
# Create an organization
curl -X POST "http://localhost:8000/api/v1/org/create" ^
  -H "Content-Type: application/json" ^
  -d "{\"organization_name\": \"TestOrg\", \"email\": \"admin@test.com\", \"password\": \"test123\"}"
```

If this works, MongoDB is connected! 🎉


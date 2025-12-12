# Troubleshooting Guide

## Issue: `/docs` Page Not Loading

### What Was Wrong
The authentication middleware was potentially blocking access to the FastAPI documentation pages and their static assets.

### What Was Fixed
1. ✅ Updated middleware to explicitly allow all docs-related paths
2. ✅ Explicitly enabled docs in FastAPI configuration
3. ✅ Added better path matching for public endpoints

### Current Status
- Server should be running on `http://localhost:8000`
- MongoDB is connected ✅
- Code has been updated to fix docs access

## Steps to Fix

### Step 1: Restart the Server
The server needs to be restarted to apply the changes:

1. **Stop the current server:**
   - Press `Ctrl+C` in the terminal where the server is running

2. **Start it again:**
   ```bash
   python -m uvicorn app.main:app --reload
   ```

3. **Wait for startup messages:**
   ```
   INFO:     Uvicorn running on http://127.0.0.1:8000
   ✅ Connected to MongoDB: mongodb://localhost:27017
   ✅ Master Database: wedding_company
   INFO:     Application startup complete.
   ```

### Step 2: Test the Endpoints

**Try these URLs in your browser:**

1. **Root endpoint:**
   ```
   http://localhost:8000/
   ```
   Should show: `{"message": "Organization Management Service API", ...}`

2. **Health check:**
   ```
   http://localhost:8000/health
   ```
   Should show: `{"status": "healthy", "mongodb": "connected", ...}`

3. **API Documentation:**
   ```
   http://localhost:8000/docs
   ```
   Should show the Swagger UI interface

4. **Alternative Docs:**
   ```
   http://localhost:8000/redoc
   ```
   Should show the ReDoc interface

### Step 3: If Still Not Working

**Check Browser Console:**
1. Open browser Developer Tools (F12)
2. Go to Console tab
3. Look for any red error messages
4. Share those errors

**Check Server Logs:**
Look at your terminal where the server is running for any error messages.

**Try Different Browser:**
- Sometimes browser cache causes issues
- Try incognito/private mode
- Try a different browser

**Test with curl/Postman:**
```bash
# Test if server is responding
curl http://localhost:8000/

# Test health endpoint
curl http://localhost:8000/health

# Test OpenAPI JSON (needed for docs)
curl http://localhost:8000/openapi.json
```

## Common Issues

### Issue: "Connection Refused"
**Cause:** Server is not running
**Fix:** Start the server with `python -m uvicorn app.main:app --reload`

### Issue: "Internal Server Error"
**Cause:** Usually MongoDB connection issue or code error
**Fix:** 
1. Check MongoDB is running
2. Check server terminal for error messages
3. Verify `.env` file has correct MongoDB URL

### Issue: Blank Page or "Cannot GET /docs"
**Cause:** Middleware blocking or FastAPI docs disabled
**Fix:** Already fixed in the code - restart server

### Issue: Page Loads But Shows Errors
**Cause:** JavaScript errors or CORS issues
**Fix:** Check browser console (F12) for specific errors

## Quick Test Commands

```bash
# 1. Check if server is running
curl http://localhost:8000/health

# 2. Create an organization (test API)
curl -X POST "http://localhost:8000/api/v1/org/create" ^
  -H "Content-Type: application/json" ^
  -d "{\"organization_name\": \"TestOrg\", \"email\": \"admin@test.com\", \"password\": \"test123\"}"

# 3. Check OpenAPI JSON
curl http://localhost:8000/openapi.json
```

## Still Having Issues?

If none of the above works, please share:
1. What URL you're trying to access
2. What you see (blank page, error message, etc.)
3. Any error messages from:
   - Browser console (F12)
   - Server terminal
4. Screenshot if possible


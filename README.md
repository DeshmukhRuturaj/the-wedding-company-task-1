# Organization Management Service

A multi-tenant backend service built with FastAPI and MongoDB for managing organizations in a dynamic, scalable architecture.

## Features

- **Multi-tenant Architecture**: Each organization gets its own MongoDB collection
- **Dynamic Collection Creation**: Collections are created programmatically when organizations are created
- **JWT Authentication**: Secure admin authentication with JWT tokens
- **RESTful API**: Clean REST API endpoints for organization management
- **Password Security**: Bcrypt password hashing for secure credential storage

## Tech Stack

- **Framework**: FastAPI (Python 3.8+)
- **Database**: MongoDB (with Motor async driver)
- **Authentication**: JWT (python-jose)
- **Password Hashing**: Bcrypt (passlib)

## Project Structure

```
wedding company/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py              # Configuration settings
│   ├── models/                # Pydantic models and schemas
│   │   ├── organization.py
│   │   └── auth.py
│   ├── services/              # Business logic layer
│   │   ├── organization_service.py
│   │   └── auth_service.py
│   ├── routers/               # API route handlers
│   │   ├── organization.py
│   │   └── auth.py
│   ├── utils/                 # Utility functions
│   │   ├── database.py        # Database connection and collection management
│   │   └── auth.py            # JWT and password utilities
│   └── middleware/            # Custom middleware
│       └── auth_middleware.py # JWT authentication middleware
├── requirements.txt
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.8 or higher
- MongoDB 4.4 or higher (running locally or accessible remotely)
- pip (Python package manager)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "wedding company"
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Create a .env file in the project root
   # On Windows (PowerShell):
   Copy-Item .env.example .env
   
   # On Linux/Mac:
   cp .env.example .env
   ```
   
   Edit the `.env` file and configure:
   ```env
   # MongoDB Connection
   MONGODB_URL=mongodb://localhost:27017
   MASTER_DB_NAME=wedding_company
   
   # JWT Secret Key (change this to a strong random key)
   SECRET_KEY=your-secret-key-change-in-production
   ```
   
   **Note:** The database name `wedding_company` will be created automatically when you first run the application.

5. **Start MongoDB and Verify Connection**
   
   **Option A: Local MongoDB**
   ```bash
   # Make sure MongoDB is running on localhost:27017
   # Windows (if installed as service, it should auto-start)
   # Or start manually:
   mongod
   
   # Linux/Mac
   sudo systemctl start mongod
   # Or:
   mongod
   ```
   
   **Option B: MongoDB Atlas (Cloud)**
   ```env
   # Update .env with your Atlas connection string:
   MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
   ```
   
   **Verify Connection:**
   ```bash
   # Test MongoDB connection
   mongosh
   # Or if using old mongo client:
   mongo
   
   # Once connected, you can list databases:
   show dbs
   ```
   
   The database `wedding_company` will be created automatically when the application starts.

## Running the Application

1. **Start the FastAPI server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Access the API**
   - API Base URL: `http://localhost:8000`
   - Interactive API Docs (Swagger): `http://localhost:8000/docs`
   - Alternative API Docs (ReDoc): `http://localhost:8000/redoc`

## API Endpoints

### 1. Create Organization
**POST** `/api/v1/org/create`

Creates a new organization with an admin user and dynamically creates a MongoDB collection.

**Request Body:**
```json
{
  "organization_name": "Acme Corp",
  "email": "admin@acme.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "organization_name": "Acme Corp",
  "collection_name": "org_acme_corp",
  "admin_email": "admin@acme.com",
  "created_at": "2024-01-15T10:30:00",
  "is_active": true
}
```

### 2. Get Organization
**GET** `/api/v1/org/get?organization_name=Acme Corp`

Retrieves organization details from the Master Database.

**Response:**
```json
{
  "organization_name": "Acme Corp",
  "collection_name": "org_acme_corp",
  "admin_email": "admin@acme.com",
  "created_at": "2024-01-15T10:30:00",
  "is_active": true
}
```

### 3. Update Organization
**PUT** `/api/v1/org/update?organization_name=Acme Corp`

Updates organization details. Requires authentication. If organization name changes, migrates collection data.

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Request Body:**
```json
{
  "new_organization_name": "Acme Corporation",
  "email": "newadmin@acme.com",
  "password": "newpassword123"
}
```

**Note:** All fields in the request body are optional.

### 4. Delete Organization
**DELETE** `/api/v1/org/delete?organization_name=Acme Corp`

Deletes an organization and its collection. Requires authentication.

**Headers:**
```
Authorization: Bearer <jwt_token>
```

**Response:**
```json
{
  "message": "Organization 'Acme Corp' deleted successfully",
  "organization_name": "Acme Corp"
}
```

### 5. Admin Login
**POST** `/api/v1/admin/login`

Authenticates an admin user and returns a JWT token.

**Request Body:**
```json
{
  "email": "admin@acme.com",
  "password": "securepassword123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "organization_name": "Acme Corp",
  "admin_email": "admin@acme.com"
}
```

## Usage Examples

### Using cURL

1. **Create an organization:**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/org/create" \
     -H "Content-Type: application/json" \
     -d '{
       "organization_name": "TechStart",
       "email": "admin@techstart.com",
       "password": "admin123"
     }'
   ```

2. **Login as admin:**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/admin/login" \
     -H "Content-Type: application/json" \
     -d '{
       "email": "admin@techstart.com",
       "password": "admin123"
     }'
   ```

3. **Get organization (using token from login):**
   ```bash
   curl -X GET "http://localhost:8000/api/v1/org/get?organization_name=TechStart"
   ```

4. **Update organization:**
   ```bash
   curl -X PUT "http://localhost:8000/api/v1/org/update?organization_name=TechStart" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer <your_jwt_token>" \
     -d '{
       "email": "newadmin@techstart.com"
     }'
   ```

5. **Delete organization:**
   ```bash
   curl -X DELETE "http://localhost:8000/api/v1/org/delete?organization_name=TechStart" \
     -H "Authorization: Bearer <your_jwt_token>"
   ```

### Using Python requests

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# Create organization
response = requests.post(f"{BASE_URL}/org/create", json={
    "organization_name": "MyCompany",
    "email": "admin@mycompany.com",
    "password": "password123"
})
print(response.json())

# Login
response = requests.post(f"{BASE_URL}/admin/login", json={
    "email": "admin@mycompany.com",
    "password": "password123"
})
token = response.json()["access_token"]

# Get organization
response = requests.get(
    f"{BASE_URL}/org/get",
    params={"organization_name": "MyCompany"}
)
print(response.json())

# Update organization
response = requests.put(
    f"{BASE_URL}/org/update",
    params={"organization_name": "MyCompany"},
    headers={"Authorization": f"Bearer {token}"},
    json={"email": "newadmin@mycompany.com"}
)
print(response.json())
```

## Database Architecture

### Master Database
The master database (`wedding_company` by default) contains:

1. **`organizations` collection**: Stores organization metadata
   - `organization_name`: Unique organization identifier
   - `collection_name`: Name of the organization's dedicated collection
   - `admin_email`: Admin user's email
   - `admin_user_id`: Reference to admin user
   - `created_at`, `updated_at`: Timestamps
   - `is_active`: Status flag

2. **`admin_users` collection**: Stores admin user credentials
   - `email`: Admin email (unique)
   - `hashed_password`: Bcrypt hashed password
   - `organization_name`: Associated organization
   - `organization_id`: Reference to organization
   - `created_at`: Timestamp
   - `is_active`: Status flag

### Dynamic Collections
Each organization gets its own collection following the pattern: `org_<organization_name>`

- Collections are created dynamically when organizations are created
- Collections are deleted when organizations are deleted
- Data is migrated when organization names are updated

## Testing

You can test the API using:
- The interactive Swagger UI at `/docs`
- cURL commands (see examples above)
- Postman or any HTTP client
- Python requests library

## Security Considerations

1. **JWT Secret Key**: Change the `SECRET_KEY` in production to a strong, random value
2. **Password Hashing**: All passwords are hashed using bcrypt
3. **Authentication**: Protected endpoints require valid JWT tokens
4. **CORS**: Currently allows all origins - restrict in production
5. **Environment Variables**: Never commit `.env` file with real credentials

## Error Handling

The API returns appropriate HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad Request (validation errors)
- `401`: Unauthorized (authentication failed)
- `403`: Forbidden (insufficient permissions)
- `404`: Not Found (resource doesn't exist)
- `500`: Internal Server Error

## Future Enhancements

- Role-based access control (RBAC)
- Organization-level API rate limiting
- Audit logging
- Soft delete for organizations
- Organization data export/import
- Multi-admin support per organization
- Organization settings and configuration

## License

This project is created as part of a backend intern assignment.


# Architecture Diagram

## High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Applications                      │
│              (Web, Mobile, Postman, cURL, etc.)                  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ HTTP/REST API
                             │
┌────────────────────────────▼────────────────────────────────────┐
│                    FastAPI Application Layer                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    API Routers                            │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │  │
│  │  │ Organization │  │    Auth      │  │   Health     │   │  │
│  │  │   Router     │  │   Router     │  │   Check      │   │  │
│  │  └──────┬───────┘  └──────┬───────┘  └──────────────┘   │  │
│  └─────────┼──────────────────┼──────────────────────────────┘  │
│            │                  │                                  │
│  ┌─────────▼──────────────────▼──────────────────────────────┐  │
│  │              Authentication Middleware                     │  │
│  │         (JWT Token Validation & Extraction)                │  │
│  └─────────┬──────────────────┬──────────────────────────────┘  │
│            │                  │                                  │
│  ┌─────────▼──────────────────▼──────────────────────────────┐  │
│  │                    Service Layer                           │  │
│  │  ┌──────────────────┐  ┌──────────────────┐               │  │
│  │  │ Organization     │  │   Auth Service   │               │  │
│  │  │   Service        │  │                  │               │  │
│  │  │                  │  │                  │               │  │
│  │  │ - Create Org     │  │ - Login          │               │  │
│  │  │ - Get Org        │  │ - Token Gen      │               │  │
│  │  │ - Update Org     │  │                  │               │  │
│  │  │ - Delete Org     │  │                  │               │  │
│  │  └────────┬─────────┘  └────────┬─────────┘               │  │
│  └───────────┼──────────────────────┼──────────────────────────┘  │
│              │                      │                              │
│  ┌───────────▼──────────────────────▼──────────────────────────┐  │
│  │                    Utility Layer                             │  │
│  │  ┌──────────────────┐  ┌──────────────────┐                 │  │
│  │  │  Database Utils  │  │   Auth Utils     │                 │  │
│  │  │                  │  │                  │                 │  │
│  │  │ - Collection Mgmt│  │ - JWT Encode/    │                 │  │
│  │  │ - Migration      │  │   Decode         │                 │  │
│  │  │ - Connection     │  │ - Password Hash   │                 │  │
│  │  └────────┬─────────┘  └──────────────────┘                 │  │
│  └───────────┼──────────────────────────────────────────────────┘  │
└──────────────┼───────────────────────────────────────────────────┘
               │
               │ Motor (Async MongoDB Driver)
               │
┌──────────────▼───────────────────────────────────────────────────┐
│                        MongoDB Database                           │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │              Master Database (master_db)                    │  │
│  │                                                             │  │
│  │  ┌────────────────────┐  ┌────────────────────┐          │  │
│  │  │  organizations     │  │   admin_users      │          │  │
│  │  │  Collection        │  │   Collection       │          │  │
│  │  │                    │  │                    │          │  │
│  │  │ - org_name         │  │ - email            │          │  │
│  │  │ - collection_name  │  │ - hashed_password  │          │  │
│  │  │ - admin_email      │  │ - organization_name│          │  │
│  │  │ - admin_user_id    │  │ - organization_id │          │  │
│  │  │ - timestamps       │  │ - timestamps       │          │  │
│  │  └────────────────────┘  └────────────────────┘          │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │         Dynamic Organization Collections                    │  │
│  │                                                             │  │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │  │
│  │  │ org_acme_corp│  │ org_techstart│  │ org_company3 │    │  │
│  │  │              │  │              │  │              │    │  │
│  │  │ [Org Data]   │  │ [Org Data]   │  │ [Org Data]   │    │  │
│  │  └──────────────┘  └──────────────┘  └──────────────┘    │  │
│  │                                                             │  │
│  │  ... (one collection per organization)                      │  │
│  └────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagrams

### 1. Create Organization Flow

```
Client
  │
  │ POST /api/v1/org/create
  │ {org_name, email, password}
  │
  ▼
FastAPI Router
  │
  │
  ▼
Organization Service
  │
  ├─► Check org exists? ──No──► Continue
  │   │
  │   Yes
  │   │
  │   └─► Return 400 Error
  │
  ├─► Hash password (bcrypt)
  │
  ├─► Create admin user in master_db.admin_users
  │
  ├─► Create organization in master_db.organizations
  │
  └─► Create dynamic collection: org_<name>
      │
      └─► Return success response
```

### 2. Admin Login Flow

```
Client
  │
  │ POST /api/v1/admin/login
  │ {email, password}
  │
  ▼
Auth Router
  │
  ▼
Auth Service
  │
  ├─► Find admin by email in master_db.admin_users
  │   │
  │   └─► Not found? ──► Return 401
  │
  ├─► Verify password (bcrypt)
  │   │
  │   └─► Invalid? ──► Return 401
  │
  └─► Generate JWT token
      │
      │ Token contains:
      │ - email
      │ - organization_name
      │ - admin_id
      │
      └─► Return token
```

### 3. Update Organization Flow (with Collection Migration)

```
Client
  │
  │ PUT /api/v1/org/update?org_name=X
  │ Authorization: Bearer <token>
  │ {new_org_name, email, password}
  │
  ▼
Auth Middleware
  │
  ├─► Validate JWT token
  │   │
  │   └─► Invalid? ──► Return 401
  │
  └─► Extract admin info
      │
      ▼
Organization Service
  │
  ├─► Verify admin owns organization
  │   │
  │   └─► No? ──► Return 403
  │
  ├─► If new_org_name provided:
  │   │
  │   ├─► Check new name doesn't exist
  │   │
  │   ├─► Migrate data: org_old → org_new
  │   │   │
  │   │   └─► Copy all documents
  │   │
  │   └─► Delete old collection
  │
  ├─► Update master_db.organizations
  │
  └─► Update master_db.admin_users (if email/password changed)
      │
      └─► Return updated organization
```

### 4. Delete Organization Flow

```
Client
  │
  │ DELETE /api/v1/org/delete?org_name=X
  │ Authorization: Bearer <token>
  │
  ▼
Auth Middleware ──► Validate token
  │
  ▼
Organization Service
  │
  ├─► Verify admin owns organization
  │   │
  │   └─► No? ──► Return 403
  │
  ├─► Delete organization collection: org_<name>
  │
  ├─► Delete admin user from master_db.admin_users
  │
  └─► Delete organization from master_db.organizations
      │
      └─► Return success
```

## Component Interaction Diagram

```
┌─────────────┐
│   Router    │
└──────┬──────┘
       │
       │ Calls methods
       │
┌──────▼──────────┐
│    Service      │
│  (Business      │
│   Logic)        │
└──────┬──────────┘
       │
       │ Uses utilities
       │
┌──────▼──────────┐      ┌──────────────┐
│  Database Utils │◄─────┤   MongoDB    │
│                 │      │  Connection  │
│ - Collections   │      │              │
│ - Migration     │      └──────────────┘
└─────────────────┘

┌─────────────┐
│   Router    │
└──────┬──────┘
       │
       │ Calls methods
       │
┌──────▼──────────┐
│  Auth Service   │
└──────┬──────────┘
       │
       │ Uses utilities
       │
┌──────▼──────────┐
│   Auth Utils    │
│                 │
│ - JWT           │
│ - Password Hash │
└─────────────────┘
```

## Security Flow

```
Request
  │
  ▼
┌─────────────────┐
│ Auth Middleware │
└────────┬────────┘
         │
         ├─► Public Endpoint? ──Yes──► Allow
         │
         No
         │
         ├─► Extract Bearer token
         │
         ├─► Decode JWT
         │   │
         │   └─► Invalid? ──► Return 401
         │
         └─► Attach admin info to request.state
             │
             ▼
         Protected Endpoint
             │
             └─► Verify admin owns resource
                 │
                 └─► No? ──► Return 403
```

## Database Schema

### Master Database Collections

**organizations:**
```json
{
  "_id": ObjectId("..."),
  "organization_name": "Acme Corp",
  "collection_name": "org_acme_corp",
  "admin_email": "admin@acme.com",
  "admin_user_id": ObjectId("..."),
  "created_at": ISODate("2024-01-15T10:30:00Z"),
  "updated_at": ISODate("2024-01-15T10:30:00Z"),
  "is_active": true
}
```

**admin_users:**
```json
{
  "_id": ObjectId("..."),
  "email": "admin@acme.com",
  "hashed_password": "$2b$12$...",
  "organization_name": "Acme Corp",
  "organization_id": ObjectId("..."),
  "created_at": ISODate("2024-01-15T10:30:00Z"),
  "is_active": true
}
```

### Dynamic Organization Collection

**org_acme_corp:**
```json
{
  "_id": ObjectId("..."),
  // Organization-specific data
  // Schema is flexible and can vary per organization
}
```

## Deployment Architecture (Future)

```
                    ┌─────────────┐
                    │ Load Balancer│
                    └──────┬───────┘
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
┌───────▼──────┐  ┌────────▼──────┐  ┌───────▼──────┐
│ FastAPI      │  │ FastAPI       │  │ FastAPI      │
│ Instance 1   │  │ Instance 2    │  │ Instance N   │
└───────┬──────┘  └────────┬──────┘  └───────┬──────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    ┌──────▼───────┐
                    │   MongoDB    │
                    │   Replica    │
                    │     Set      │
                    │              │
                    │ ┌──────────┐│
                    │ │ Primary  ││
                    │ └──────────┘│
                    │ ┌──────────┐│
                    │ │ Secondary││
                    │ └──────────┘│
                    └──────────────┘
```

This architecture supports horizontal scaling of the API layer while maintaining a shared MongoDB cluster with replication for high availability.


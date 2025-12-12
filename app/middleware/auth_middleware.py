from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from app.utils.auth import decode_access_token


class AuthMiddleware(BaseHTTPMiddleware):
    """Middleware to extract and validate JWT tokens from Authorization header"""
    
    # Public endpoints that don't require authentication
    PUBLIC_ENDPOINTS = [
        "/api/admin/login",
        "/api/org/create",
        "/api/org/get",
        "/docs",
        "/openapi.json",
        "/redoc"
    ]
    
    async def dispatch(self, request: Request, call_next):
        # Skip auth for public endpoints and docs-related paths
        path = request.url.path
        
        # Check if it's a public endpoint
        is_public = any(path.startswith(endpoint) for endpoint in self.PUBLIC_ENDPOINTS)
        
        # Also allow root, health, and static docs files
        if (is_public or 
            path == "/" or 
            path == "/health" or
            path.startswith("/docs") or
            path.startswith("/openapi.json") or
            path.startswith("/redoc") or
            path.startswith("/static")):
            response = await call_next(request)
            return response
        
        # Extract token from Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing or invalid authorization header"
            )
        
        token = auth_header.split(" ")[1]
        
        try:
            # Validate token and attach to request state
            token_data = decode_access_token(token)
            request.state.current_admin = token_data
        except HTTPException:
            raise
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
        
        response = await call_next(request)
        return response


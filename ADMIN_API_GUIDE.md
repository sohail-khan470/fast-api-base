# Admin API Usage Guide

## Security Requirements

All admin endpoints require **DUAL authentication**:
1. **API-Key header** - Internal API key for service-to-service authentication
2. **Authorization header** - JWT Bearer token with ADMIN role

## Setup

1. Get your API key from `.env`:
   ```
   INTERNAL_API_KEY=5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g
   ```

2. Login to get JWT token:
   ```bash
   POST /api/v1/auth/login
   {
     "email": "admin@recruitflow.se",
     "password": "admin123"
   }
   ```
   
   Response includes: `auth.access_token`

## Example Requests

### 1. List All Modules
```bash
curl -X GET "http://localhost:8000/api/v1/admin/modules" \
  -H "API-Key: 5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 2. Create New Module
```bash
curl -X POST "http://localhost:8000/api/v1/admin/modules" \
  -H "API-Key: 5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "module_key": "calendar",
    "display_name": "Calendar Module",
    "icon_name": "calendar_today",
    "sort_order": 8,
    "is_active": true
  }'
```

### 3. Create Permission Key
```bash
curl -X POST "http://localhost:8000/api/v1/admin/permission-keys" \
  -H "API-Key: 5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "key_name": "schedule",
    "description": "Permission to schedule events"
  }'
```

### 4. Create Permission
```bash
curl -X POST "http://localhost:8000/api/v1/admin/permissions" \
  -H "API-Key: 5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "module_id": "uuid-of-module",
    "permission_key_id": "uuid-of-permission-key",
    "display_name": "Calendar Read Access",
    "is_active": true
  }'
```

### 5. Assign Permissions to Role (Bulk)
```bash
curl -X POST "http://localhost:8000/api/v1/admin/role-permissions/bulk" \
  -H "API-Key: 5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "role_id": "uuid-of-role",
    "permission_ids": [
      "permission-uuid-1",
      "permission-uuid-2",
      "permission-uuid-3"
    ]
  }'
```

### 6. Get Role Permissions (Filtered)
```bash
curl -X GET "http://localhost:8000/api/v1/admin/role-permissions?role_id=UUID_HERE" \
  -H "API-Key: 5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 7. Delete Permission from Role
```bash
curl -X DELETE "http://localhost:8000/api/v1/admin/role-permissions?role_id=UUID&permission_id=UUID" \
  -H "API-Key: 5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Postman Setup

1. Create a new request
2. Add headers:
   - `API-Key`: `5f3678a3-4f5e-6d7e-8f9a-1b2c3d4e5f6g`
   - `Authorization`: `Bearer <your_jwt_token>`
3. Set Content-Type to `application/json` for POST/PUT requests

## Available Endpoints

### Modules
- `GET    /api/v1/admin/modules` - List all modules
- `GET    /api/v1/admin/modules/{id}` - Get module
- `POST   /api/v1/admin/modules` - Create module
- `PUT    /api/v1/admin/modules/{id}` - Update module
- `DELETE /api/v1/admin/modules/{id}` - Delete module

### Permission Keys
- `GET    /api/v1/admin/permission-keys` - List all permission keys
- `GET    /api/v1/admin/permission-keys/{id}` - Get permission key
- `POST   /api/v1/admin/permission-keys` - Create permission key
- `PUT    /api/v1/admin/permission-keys/{id}` - Update permission key
- `DELETE /api/v1/admin/permission-keys/{id}` - Delete permission key

### Permissions
- `GET    /api/v1/admin/permissions` - List all permissions (detailed)
- `GET    /api/v1/admin/permissions/{id}` - Get permission
- `POST   /api/v1/admin/permissions` - Create permission
- `PUT    /api/v1/admin/permissions/{id}` - Update permission
- `DELETE /api/v1/admin/permissions/{id}` - Delete permission

### Role Permissions
- `GET    /api/v1/admin/role-permissions?role_id={uuid}` - List role permissions
- `POST   /api/v1/admin/role-permissions` - Assign permission to role
- `POST   /api/v1/admin/role-permissions/bulk` - Bulk assign permissions
- `DELETE /api/v1/admin/role-permissions?role_id={uuid}&permission_id={uuid}` - Remove permission
- `DELETE /api/v1/admin/role-permissions/role/{role_id}` - Remove all permissions from role

## Error Responses

### 401 Unauthorized - Missing/Invalid API Key
```json
{
  "detail": "Invalid API-Key"
}
```

### 401 Unauthorized - Missing/Invalid JWT Token
```json
{
  "detail": "Could not validate credentials"
}
```

### 403 Forbidden - Not Admin
```json
{
  "detail": "Admin access required"
}
```

### 400 Bad Request - Duplicate Entry
```json
{
  "detail": "Module with key 'calendar' already exists"
}
```

### 404 Not Found
```json
{
  "detail": "Module not found"
}
```

## Testing in Swagger UI

Visit: http://localhost:8000/docs

1. Click "Authorize" button
2. For HTTPBearer: Enter `Bearer YOUR_JWT_TOKEN`
3. For API Key: You'll need to add it manually in each request header

Note: Swagger UI may require manual API-Key header addition for each request.

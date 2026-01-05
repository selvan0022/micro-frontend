# Authentication & Authorization Flow

## System Overview

The platform supports **dual authentication modes**:
1. **Database Mode** - Credentials stored in PostgreSQL
2. **JSON Configuration Mode** - Credentials in config file (development/testing)

## Authentication Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER (Frontend)                            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ↓
                   ┌──────────────────┐
                   │   Auth Module    │
                   │   (React)        │
                   └────────┬─────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ↓                   ↓                   ↓
   ┌─────────┐       ┌──────────┐       ┌──────────────┐
   │ Login   │       │ Register │       │ Forgot Pass  │
   └────┬────┘       └────┬─────┘       └────┬─────────┘
        │                 │                   │
        └─────────┬───────┴───────────────────┘
                  │
                  ↓ (HTTPS POST /api/auth/login)
         ┌────────────────────┐
         │  Java Auth Service │
         │  (Spring Security) │
         └─────────┬──────────┘
                   │
       ┌───────────┴───────────┐
       │                       │
       ↓ (if DB mode)          ↓ (if JSON mode)
    ┌──────────┐            ┌─────────────┐
    │PostgreSQL│            │JSON Config  │
    │ Users    │            │ File        │
    └────┬─────┘            └──────┬──────┘
         │                        │
         └───────────┬────────────┘
                     │
                     ↓
            ┌──────────────────┐
            │ Validate Creds   │
            │ Hash Comparison  │
            └────────┬─────────┘
                     │
                     ↓
            ┌──────────────────┐
            │  Load User Roles │
            │  (RBAC)          │
            └────────┬─────────┘
                     │
                     ↓
            ┌──────────────────┐
            │ Generate JWT     │
            │ Token + Refresh  │
            └────────┬─────────┘
                     │
                     ↓ (HTTPS Response)
            ┌──────────────────┐
            │Frontend receives │
            │ JWT + Refresh    │
            └────────┬─────────┘
                     │
                     ↓
            ┌──────────────────┐
            │ Store in         │
            │ localStorage     │
            │ Set HTTP-only    │
            │ cookie (Refresh) │
            └──────────────────┘
```

## Detailed Flow Diagrams

### 1. Login Flow (Database Mode)

```
User enters credentials
    ↓
Auth Module validates format
    ↓
POST /api/auth/login
{
  "username": "user@example.com",
  "password": "password123"
}
    ↓
Java AuthService.authenticate()
    ↓
Lookup user in PostgreSQL users table
    ↓
User found? → NO → Return 401 Unauthorized
                └─ → Log failed attempt
    ↓ YES
Compare password hash using bcrypt
    ↓
Hash match? → NO → Return 401 Unauthorized
           └─ → Increment failed login counter
    ↓ YES
Check if user account is active
    ↓
Account active? → NO → Return 403 Forbidden
               └─ → Account locked/disabled
    ↓ YES
Load user roles from user_roles table
    ↓
Load permissions for each role
    ↓
Generate JWT token with claims:
{
  "sub": "user_id",
  "username": "user@example.com",
  "roles": ["USER", "ADMIN"],
  "permissions": ["read", "write", "export"],
  "exp": current_time + 1_hour,
  "iat": current_time
}
    ↓
Generate refresh token (7 days expiry)
    ↓
Store refresh token in PostgreSQL with user reference
    ↓
Return response:
{
  "accessToken": "eyJhbGc...",
  "refreshToken": "eyJhbGc...",
  "expiresIn": 3600,
  "tokenType": "Bearer",
  "user": {
    "id": "uuid",
    "username": "user@example.com",
    "roles": ["USER"],
    "permissions": ["read", "export"]
  }
}
    ↓
Frontend stores:
  - accessToken in localStorage
  - refreshToken in HTTP-only cookie
    ↓
Frontend redirects to dashboard
    ↓
User logged in ✓
```

### 2. Login Flow (JSON Config Mode)

```
User enters credentials
    ↓
Auth Module validates format
    ↓
POST /api/auth/login
{
  "username": "admin",
  "password": "admin123"
}
    ↓
Java AuthService.authenticate()
    ↓
Load auth-config.json from classpath
    ↓
Find user in JSON users array
    ↓
User found? → NO → Return 401 Unauthorized
    ↓ YES
Compare password hash with JSON password field
    ↓
Hash match? → NO → Return 401 Unauthorized
    ↓ YES
Load user roles from JSON config
    ↓
Generate JWT token (same as DB mode)
    ↓
Return response with token and user info
    ↓
Frontend stores tokens
    ↓
User logged in ✓
```

### 3. Request Authorization Flow

```
Frontend component needs data
    ↓
Create HTTP request with Authorization header
Authorization: Bearer eyJhbGc...
    ↓
API Gateway receives request
    ↓
Spring Security Filter Chain
    ↓
JwtAuthenticationFilter extracts token
    ↓
Token present? → NO → Return 401 Unauthorized
    ↓ YES
Validate JWT signature using secret key
    ↓
Signature valid? → NO → Return 401 Unauthorized
    ↓ YES
Check token expiration
    ↓
Token expired? → NO → Continue
             → YES → Return 401 Unauthorized
    ↓
Extract claims from token
    ↓
Load user details from database/cache
    ↓
Check user permissions against endpoint requirements
    ↓
Permission granted? → NO → Return 403 Forbidden
                   → YES → Continue
    ↓
Proceed with request execution
    ↓
Response returned to frontend
```

### 4. Token Refresh Flow

```
Frontend detects access token near expiry
    ↓
POST /api/auth/refresh
{
  "refreshToken": "eyJhbGc..."
}
    ↓
Java AuthService.refreshToken()
    ↓
Validate refresh token signature and expiration
    ↓
Token valid? → NO → Return 401 Unauthorized (force login)
           → YES → Continue
    ↓
Check if refresh token exists in database
    ↓
Token in DB? → NO → Return 401 Unauthorized (token revoked)
            → YES → Continue
    ↓
Load user and permissions
    ↓
Generate new access token
    ↓
Generate new refresh token (reset expiry)
    ↓
Invalidate old refresh token in database
    ↓
Store new refresh token in database
    ↓
Return new tokens to frontend
    ↓
Frontend updates stored tokens
    ↓
Continue using new access token ✓
```

### 5. Logout Flow

```
User clicks logout button
    ↓
POST /api/auth/logout
{
  "refreshToken": "eyJhbGc..."
}
    ↓
Java AuthService.logout()
    ↓
Mark refresh token as revoked in database
    ↓
Clear any cached user data (Redis)
    ↓
Log audit entry (user logged out)
    ↓
Return 200 OK
    ↓
Frontend clears localStorage
    ↓
Frontend clears cookies
    ↓
Frontend redirects to login page
    ↓
User logged out ✓
```

## Role-Based Access Control (RBAC)

### Role Hierarchy

```
SUPER_ADMIN
    ├── All permissions
    └── Can manage users, roles, features

ADMIN
    ├── Read, Write, Delete operations
    ├── Export data
    ├── View reports
    └── Cannot manage system users

MANAGER
    ├── Read, Write operations (own department)
    ├── Export data
    ├── View filtered reports
    └── Cannot delete

USER
    ├── Read operations
    ├── Export data
    └── View own data only

VIEWER
    └── Read operations only
```

### Database Schema

```sql
-- Users table
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  username VARCHAR(255) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  first_name VARCHAR(255),
  last_name VARCHAR(255),
  is_active BOOLEAN NOT NULL DEFAULT true,
  is_locked BOOLEAN NOT NULL DEFAULT false,
  failed_login_attempts INT DEFAULT 0,
  last_login TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Roles table
CREATE TABLE roles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) UNIQUE NOT NULL,
  description TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Permissions table
CREATE TABLE permissions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) UNIQUE NOT NULL,
  description TEXT,
  resource VARCHAR(255) NOT NULL,
  action VARCHAR(255) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- User-Role mapping (many-to-many)
CREATE TABLE user_roles (
  user_id UUID REFERENCES users(id) ON DELETE CASCADE,
  role_id UUID REFERENCES roles(id) ON DELETE CASCADE,
  assigned_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, role_id)
);

-- Role-Permission mapping (many-to-many)
CREATE TABLE role_permissions (
  role_id UUID REFERENCES roles(id) ON DELETE CASCADE,
  permission_id UUID REFERENCES permissions(id) ON DELETE CASCADE,
  granted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (role_id, permission_id)
);

-- Refresh tokens table
CREATE TABLE refresh_tokens (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  token_hash VARCHAR(255) NOT NULL UNIQUE,
  expires_at TIMESTAMP NOT NULL,
  revoked BOOLEAN NOT NULL DEFAULT false,
  revoked_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Audit log
CREATE TABLE audit_log (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  action VARCHAR(255) NOT NULL,
  resource_type VARCHAR(255),
  resource_id VARCHAR(255),
  details JSONB,
  ip_address VARCHAR(45),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

## Permission Model

### Grid Operations
```
grid.read      - View grid data
grid.write     - Modify grid data
grid.delete    - Delete grid rows
grid.export    - Export grid data
grid.configure - Configure grid columns/behavior
```

### User Management (Admin only)
```
user.read      - View users
user.create    - Create new users
user.write     - Update users
user.delete    - Delete users
user.assign    - Assign roles to users
```

### System Configuration
```
config.read    - View configuration
config.write   - Modify configuration
feature.toggle - Toggle feature flags
```

## Security Best Practices

1. **Password Security**
   - Minimum 8 characters
   - Must contain uppercase, lowercase, numbers, special chars
   - Hash with bcrypt (cost factor 12)
   - Never store plain text

2. **Token Security**
   - JWT stored in localStorage (XSS risk) OR localStorage + httpOnly cookie
   - Refresh tokens in httpOnly cookies only (CSRF protected)
   - Short expiry for access token (1 hour)
   - Long expiry for refresh token (7 days)
   - Token rotation on refresh

3. **Session Security**
   - Redis session store with TTL
   - Single session per user (or configurable)
   - Session invalidation on logout
   - Automatic cleanup of expired sessions

4. **Communication Security**
   - HTTPS only (TLS 1.2+)
   - HSTS headers enabled
   - CORS configured restrictively
   - CSRF tokens for state-changing operations

5. **Audit & Monitoring**
   - Log all login attempts (success/failure)
   - Track failed login attempts and lock account (5 attempts)
   - Log all permission changes
   - Monitor suspicious activities
   - Alert on unusual patterns

## API Endpoints

### Authentication

```
POST   /api/auth/register          - Register new user
POST   /api/auth/login             - Login and get tokens
POST   /api/auth/refresh           - Refresh access token
POST   /api/auth/logout            - Logout and revoke tokens
POST   /api/auth/forgot-password   - Initiate password reset
POST   /api/auth/reset-password    - Reset password with token
GET    /api/auth/me                - Get current user info
PUT    /api/auth/change-password   - Change password (authenticated)
```

### User Management (ADMIN)

```
GET    /api/users                  - List all users
GET    /api/users/{id}             - Get user details
POST   /api/users                  - Create user
PUT    /api/users/{id}             - Update user
DELETE /api/users/{id}             - Delete user
POST   /api/users/{id}/roles       - Assign role to user
DELETE /api/users/{id}/roles/{rid} - Remove role from user
POST   /api/users/{id}/lock        - Lock user account
POST   /api/users/{id}/unlock      - Unlock user account
```

### Roles & Permissions (ADMIN)

```
GET    /api/roles                  - List all roles
GET    /api/roles/{id}             - Get role details
POST   /api/roles                  - Create role
PUT    /api/roles/{id}             - Update role
DELETE /api/roles/{id}             - Delete role
GET    /api/permissions            - List all permissions
GET    /api/roles/{id}/permissions - Get role permissions
POST   /api/roles/{id}/permissions - Assign permission to role
```

## Configuration Flags for Auth

```yaml
AUTH_MODE: database  # or "json"
JWT_SECRET: <secret_key>
JWT_EXPIRY_MINUTES: 60
REFRESH_TOKEN_EXPIRY_DAYS: 7
PASSWORD_MIN_LENGTH: 8
MAX_FAILED_ATTEMPTS: 5
ACCOUNT_LOCK_DURATION_MINUTES: 30
ENABLE_AUDIT_LOGGING: true
ENABLE_2FA: false  # Future enhancement
ENABLE_OAUTH2: false  # Future enhancement
```

# 🚀 Frontend Setup - Micro Frontend Architecture

## Quick Start (5 Minutes)

### 1. Install Dependencies

```bash
cd frontend

# Install all modules at once
npm install --workspaces

# Or manually
cd packages/shell && npm install
cd ../grid-component && npm install
cd ../forms-module && npm install
cd ../auth-module && npm install
cd ../ui-components && npm install
```

### 2. Start All Dev Servers

**Open 4 Terminal Windows:**

**Terminal 1: Backend (if not running)**
```bash
cd backend/python-services
python -m uvicorn main:app --reload
# http://localhost:8000
```

**Terminal 2: Host Shell**
```bash
cd frontend/packages/shell
npm run dev
# http://localhost:5173 ← MAIN APP
```

**Terminal 3: Grid Module**
```bash
cd frontend/packages/grid-component
npm run dev
# http://localhost:5172
```

**Terminal 4: Forms Module**
```bash
cd frontend/packages/forms-module
npm run dev
# http://localhost:5174
```

### 3. Open in Browser

```
http://localhost:5173
```

### 4. Login

```
Username: admin
Password: admin123
```

---

## Directory Structure

```
frontend/
├── packages/
│   ├── shell/                    # Host Application
│   │   ├── src/
│   │   │   ├── services/
│   │   │   │   └── authService.ts          # Auth logic (singleton)
│   │   │   ├── stores/
│   │   │   │   └── authStore.ts            # Zustand store
│   │   │   ├── contexts/
│   │   │   │   └── AuthContext.tsx         # Auth provider
│   │   │   ├── components/
│   │   │   │   └── ProtectedRoute.tsx      # Route guards
│   │   │   ├── pages/
│   │   │   │   └── LoginPage.tsx           # Login UI
│   │   │   ├── layouts/
│   │   │   │   └── DashboardLayout.tsx     # Main layout
│   │   │   ├── App.tsx                     # Routes & modules
│   │   │   └── main.tsx
│   │   ├── vite.config.ts                  # Module Federation
│   │   └── package.json
│   │
│   ├── grid-component/           # Remote Module 1
│   │   ├── src/
│   │   │   ├── components/
│   │   │   │   └── Grid.tsx                # Main grid component
│   │   │   ├── hooks/
│   │   │   ├── types/
│   │   │   └── index.ts
│   │   ├── vite.config.ts
│   │   └── package.json
│   │
│   ├── forms-module/             # Remote Module 2
│   │   ├── src/
│   │   │   ├── components/
│   │   │   │   ├── Forms.tsx               # Main form
│   │   │   │   └── FormCreate.tsx
│   │   │   └── index.ts
│   │   ├── vite.config.ts
│   │   └── package.json
│   │
│   ├── auth-module/              # Remote Module 3
│   │   ├── src/
│   │   │   ├── components/
│   │   │   │   ├── Auth.tsx                # Admin settings
│   │   │   │   └── UserManagement.tsx
│   │   │   └── index.ts
│   │   ├── vite.config.ts
│   │   └── package.json
│   │
│   └── ui-components/            # Shared Components
│       ├── src/
│       │   ├── Button.tsx
│       │   ├── Input.tsx
│       │   └── ...
│       ├── vite.config.ts
│       └── package.json
```

---

## Architecture: Host Controls Auth

```
┌─────────────────────────────────────────────────┐
│           SHELL (HOST) - Port 5173              │
│  ┌──────────────────────────────────────────┐  │
│  │  Auth Service (Singleton)                │  │
│  │  - Manages JWT tokens                   │  │
│  │  - Handles login/logout                 │  │
│  │  - Refreshes tokens                     │  │
│  └──────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────┐  │
│  │  Auth Store (Zustand)                    │  │
│  │  - Global auth state                    │  │
│  │  - User permissions/roles               │  │
│  └──────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────┐  │
│  │  AuthContext (React Context)             │  │
│  │  - Shares auth with all modules         │  │
│  └──────────────────────────────────────────┘  │
└─────────────────────────────────────────────────┘
   ↓                ↓                  ↓
┌──────────┐  ┌──────────┐  ┌──────────┐
│  Grid    │  │  Forms   │  │  Auth    │
│5172      │  │5174      │  │5175      │
│(Remote)  │  │(Remote)  │  │(Remote)  │
└──────────┘  └──────────┘  └──────────┘

All modules:
✅ Import useAuth() from host
✅ Get tokens automatically
✅ Can't implement auth (host controls it)
✅ Focus only on business logic
```

---

## Configuration

### Backend API (Update in shell/src/services/authService.ts)

```typescript
const apiUrl = 'http://localhost:8000/api'; // Default
```

### Shared Dependencies

These are shared between host and remote modules:

```json
{
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "@mui/material": "^5.14.0",
  "zustand": "^4.4.0"
}
```

### Module Federation Setup

Each module has `vite.config.ts` with Module Federation:

```typescript
federation({
  name: 'moduleName',
  exposes: { /* what to expose */ },
  shared: { /* shared deps */ }
})
```

---

## Using Auth in Remote Modules

### Method 1: useAuth Hook (Recommended)

```typescript
import { useAuth } from '@enterprise/shell/contexts/AuthContext';

export const MyComponent = () => {
  const { user, accessToken, hasPermission } = useAuth();

  return (
    <div>
      Hello {user?.full_name}
      {hasPermission('delete') && <button>Delete</button>}
    </div>
  );
};
```

### Method 2: Shared Axios Instance

```typescript
import { useAuth } from '@enterprise/shell/contexts/AuthContext';

export const MyComponent = () => {
  const { getAxiosInstance } = useAuth();
  const axios = getAxiosInstance();

  useEffect(() => {
    // Token included automatically
    axios.get('/api/grid/data').then(setData);
  }, []);

  return <div>{/* ... */}</div>;
};
```

### Method 3: Via Props

```typescript
interface Props {
  accessToken: string;
  user: User;
}

export const MyComponent: React.FC<Props> = ({ accessToken, user }) => {
  return <div>Hello {user.full_name}</div>;
};
```

---

## API Communication

### From Remote Module

```typescript
const response = await fetch('/api/grid/data', {
  headers: {
    // Get token from useAuth hook
    'Authorization': `Bearer ${accessToken}`,
    'Content-Type': 'application/json'
  }
});
```

### Supported Endpoints

All endpoints from Python backend:

```
POST   /api/auth/login           # Login (host only)
POST   /api/auth/refresh         # Refresh token (host only)
GET    /api/grid/data            # List grid data
POST   /api/grid/data            # Create (requires 'create' permission)
PUT    /api/grid/data/{id}       # Update (requires 'update' permission)
DELETE /api/grid/data/{id}       # Delete (requires 'delete' permission)
GET    /api/grid/categories      # Get categories
GET    /api/grid/statistics      # Get statistics
POST   /api/export/grid          # Export (requires 'export' permission)
GET    /api/export/formats       # Get export formats
```

---

## Build for Production

### Build All Modules

```bash
cd frontend

# Build host
cd packages/shell
npm run build
# Output: dist/

# Build remotes
cd ../grid-component && npm run build
cd ../forms-module && npm run build
cd ../auth-module && npm run build
cd ../ui-components && npm run build
```

### Output Structure

```
dist/
├── shell/
│   ├── index.html
│   ├── assets/
│   │   └── main.*.js
│   └── remoteEntry.js
├── grid-component/
│   ├── remoteEntry.js
│   └── assets/
├── forms-module/
│   └── ...
└── auth-module/
    └── ...
```

### Update Production URLs

In `shell/vite.config.ts`:

```typescript
remotes: {
  gridComponent: 'https://yourdomain.com/modules/grid/remoteEntry.js',
  formsModule: 'https://yourdomain.com/modules/forms/remoteEntry.js',
  authModule: 'https://yourdomain.com/modules/auth/remoteEntry.js',
}
```

### Deploy

1. **Host** → Deploy `shell/dist/` to main domain
2. **Remotes** → Deploy each `dist/` to module CDNs
3. **Rebuild host** after updating remote URLs
4. **Verify** modules load in browser

---

## Troubleshooting

### Module Not Loading

```
Uncaught Error: Failed to fetch remoteEntry.js
```

**Solution:**
1. Verify dev server is running on correct port
2. Check vite.config.ts remotes URLs
3. Check browser console for CORS errors
4. Verify remoteEntry.js exists at URL

### Auth Token Not Working

**Solution:**
1. Verify AuthProvider wraps your app
2. Check localStorage for `auth_tokens`
3. Verify token in DevTools → Application → Storage
4. Check token expiry: `jwt_decode(token)`

### CORS Errors from Backend

**Solution:**
Update backend `.env`:

```
CORS_ORIGINS=http://localhost:5173,http://localhost:5172,http://localhost:5174,http://localhost:5175
```

Restart backend and test.

### Port Already in Use

```bash
# Windows
netstat -ano | findstr :5173
taskkill /PID [PID] /F

# Mac/Linux
lsof -i :5173
kill -9 [PID]
```

---

## Creating a New Remote Module

### 1. Create Folder

```bash
cd frontend/packages
mkdir new-module
cd new-module
```

### 2. Setup Files

**package.json**
```json
{
  "name": "@enterprise/new-module",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  }
}
```

**vite.config.ts**
```typescript
import federation from '@vitejs/plugin-federation';

federation({
  name: 'newModule',
  filename: 'remoteEntry.js',
  exposes: {
    './Component': './src/Component.tsx'
  },
  shared: ['react', 'react-dom', '@mui/material'],
  server: { port: 5176 }
})
```

**src/Component.tsx**
```typescript
import { useAuth } from '@enterprise/shell';

export const Component = () => {
  const { user } = useAuth();
  return <div>Hello {user.full_name}</div>;
};

export default Component;
```

### 3. Add to Host App

In `shell/src/App.tsx`:

```typescript
const NewModule = lazy(() => import('newModule/Component'));

<Route
  path="/new"
  element={<ProtectedRoute><NewModule /></ProtectedRoute>}
/>
```

### 4. Update vite.config.ts

```typescript
remotes: {
  newModule: 'http://localhost:5176/assets/remoteEntry.js'
}
```

### 5. Start

```bash
npm run dev
# http://localhost:5176
```

---

## Best Practices

### ✅ Do's

- ✅ Use `useAuth()` hook for authentication
- ✅ Let host manage auth tokens
- ✅ Use shared dependencies (React, MUI, etc.)
- ✅ Keep modules under 100KB gzipped
- ✅ Implement error boundaries per module
- ✅ Lazy load modules with Suspense
- ✅ Follow monorepo npm workspaces

### ❌ Don'ts

- ❌ Don't implement login in modules
- ❌ Don't duplicate shared dependencies
- ❌ Don't hardcode API URLs
- ❌ Don't share global state except auth
- ❌ Don't make tight coupling between modules
- ❌ Don't skip error boundaries

---

## Environment Variables

### shell/.env (if needed)

```
VITE_API_URL=http://localhost:8000/api
VITE_AUTH_MODE=database
VITE_TOKEN_STORAGE=localStorage
```

Access in code:

```typescript
const apiUrl = import.meta.env.VITE_API_URL;
```

---

## File Reference

| File | Purpose |
|------|---------|
| `authService.ts` | JWT token management (singleton) |
| `authStore.ts` | Zustand auth state management |
| `AuthContext.tsx` | React context for auth sharing |
| `ProtectedRoute.tsx` | Route guards with permissions |
| `LoginPage.tsx` | Login UI |
| `DashboardLayout.tsx` | App layout & navigation |
| `App.tsx` | Main routes & module loading |
| `vite.config.ts` | Module Federation & build config |

---

## Testing Locally

### Demo Users

```
Admin:    admin / admin123
User:     user / user123
Viewer:   viewer / viewer123
```

### Test Permissions

**As Admin**:
- Access all pages
- See all menu items
- Can create, edit, delete

**As User**:
- Can create records
- Can view grid
- Cannot access settings

**As Viewer**:
- Can only view data
- No create/edit/delete
- No settings access

---

## Performance Tips

### 1. Lazy Load Modules

```typescript
const GridModule = lazy(() => import('gridComponent/Grid'));
```

### 2. Code Splitting

Vite auto-splits remote modules:
```
Each module = separate bundle
Each loads independently
```

### 3. Shared Dependencies

```json
"shared": {
  "react": { "singleton": true },
  "@mui/material": { "singleton": true }
}
```

Only load once = better performance

### 4. Optimize Module Size

Use tree-shaking:
```typescript
// ✅ Good
import { Button } from '@mui/material';

// ❌ Bad
import * from '@mui/material';
```

---

## Security

### Authentication Flow

1. **Login** (host only)
2. **Get tokens** (JWT access + refresh)
3. **Store safely** (localStorage or sessionStorage)
4. **Share with modules** via context
5. **Auto-refresh** via interceptors
6. **Logout** (revoke tokens)

### Token Security

- Access tokens: 30 minutes
- Refresh tokens: 30 days
- Both signed with secret key
- Revoked on logout
- Validated on every request

### CORS

Backend controls allowed origins:

```env
CORS_ORIGINS=http://localhost:5173,http://localhost:5172,...
```

---

## Next Steps

1. ✅ Start all dev servers
2. ✅ Login with admin/admin123
3. ✅ Test Grid Module (dashboard)
4. ✅ Test Forms Module (create records)
5. ✅ Test Auth Module (settings)
6. ✅ Review source code
7. ✅ Create custom module
8. ✅ Deploy to production

---

## Resources

- [Vite Module Federation](https://vite.github.io/guide/ssr.html)
- [React Context API](https://react.dev/reference/react/useContext)
- [Zustand](https://github.com/pmndrs/zustand)
- [Material-UI](https://mui.com/)

---

**Status**: ✅ Production Ready
**Date**: January 5, 2026
**Version**: 1.0.0

**Ready to use! Start the dev servers and begin building.** 🚀

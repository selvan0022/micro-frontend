# 🎨 Frontend - Micro Frontend Architecture Guide

## 📚 Documentation

| Document | Time | Purpose |
|----------|------|---------|
| **[FRONTEND-MFE-SUMMARY.md](./FRONTEND-MFE-SUMMARY.md)** | 5 min | Overview & quick start |
| **[FRONTEND-SETUP.md](./FRONTEND-SETUP.md)** | 10 min | Complete setup guide |
| **[docs/05-MFE-DESIGN.md](./docs/05-MFE-DESIGN.md)** | 15 min | Detailed architecture |

---

## 🚀 Quick Start

### Start Backend
```bash
cd backend/python-services
python -m uvicorn main:app --reload
```

### Start Frontend (4 Terminals)

**Terminal 1: Host Shell**
```bash
cd frontend/packages/shell
npm install
npm run dev
# http://localhost:5173
```

**Terminal 2: Grid Module**
```bash
cd frontend/packages/grid-component
npm install
npm run dev
# http://localhost:5172
```

**Terminal 3: Forms Module**
```bash
cd frontend/packages/forms-module
npm install
npm run dev
# http://localhost:5174
```

**Terminal 4: Auth Module**
```bash
cd frontend/packages/auth-module
npm install
npm run dev
# http://localhost:5175
```

### Login
```
http://localhost:5173
Username: admin
Password: admin123
```

---

## 🏗️ Architecture

```
Host Shell (Port 5173)
├─ Manages all authentication
├─ Controls JWT tokens
├─ Provides auth context
└─ Loads remote modules

Remote Modules
├─ Grid Component (Port 5172)
│  └─ Uses auth from host
├─ Forms Module (Port 5174)
│  └─ Uses auth from host
└─ Auth Module (Port 5175)
   └─ Uses auth from host

All modules:
✅ No auth code
✅ No token management
✅ No login page
✅ Just business logic
```

---

## 🔐 How Auth Works

### 1. Login (Host Only)
```typescript
const { login } = useAuth();
await login('admin', 'admin123');
```

### 2. Access in Modules
```typescript
const { user, hasPermission } = useAuth();
// Token automatically included in API calls
```

### 3. Token Management (Host)
- Stores tokens in localStorage
- Auto-refreshes on expiry
- Shares with all modules via context
- Logged out? All modules logout

---

## 📦 Project Structure

```
frontend/
├── packages/
│   ├── shell/                    # Host App (Port 5173)
│   │   ├── src/
│   │   │   ├── services/authService.ts
│   │   │   ├── stores/authStore.ts
│   │   │   ├── contexts/AuthContext.tsx
│   │   │   ├── components/ProtectedRoute.tsx
│   │   │   ├── pages/LoginPage.tsx
│   │   │   ├── layouts/DashboardLayout.tsx
│   │   │   └── App.tsx
│   │   └── vite.config.ts        # Module Federation
│   │
│   ├── grid-component/           # Remote (Port 5172)
│   │   └── src/components/Grid.tsx
│   │
│   ├── forms-module/             # Remote (Port 5174)
│   │   └── src/components/Forms.tsx
│   │
│   ├── auth-module/              # Remote (Port 5175)
│   │   └── src/components/Auth.tsx
│   │
│   └── ui-components/            # Shared Library
│       └── src/
```

---

## 🎯 Key Features

### Authentication
✅ JWT tokens (access + refresh)
✅ Auto token refresh
✅ Centralized auth in host
✅ Type-safe with TypeScript
✅ Zustand for state management
✅ React Context for sharing

### Remote Modules
✅ Module Federation (Vite)
✅ Independent development
✅ Independent deployment
✅ Shared dependencies
✅ Lazy loading
✅ Error boundaries

### Permissions & Roles
✅ RBAC (Role-Based Access Control)
✅ Route guards
✅ Component-level checks
✅ 3 roles (admin, user, viewer)
✅ 7 permissions

---

## 📖 Using Auth in Your Module

### Hook Method (Recommended)
```typescript
import { useAuth } from '@enterprise/shell/contexts/AuthContext';

export const MyComponent = () => {
  const { user, hasPermission, getAxiosInstance } = useAuth();

  // Check permission
  if (!hasPermission('read')) {
    return <div>No permission</div>;
  }

  // Use API
  const axios = getAxiosInstance();
  axios.get('/api/grid/data');

  return <div>Hello {user?.full_name}</div>;
};
```

### Check User
```typescript
const { user } = useAuth();
console.log(user.username);      // admin
console.log(user.roles);         // ['admin']
console.log(user.permissions);   // ['read', 'create', ...]
```

### Make API Calls
```typescript
const { getAxiosInstance } = useAuth();
const axios = getAxiosInstance();

// Token included automatically!
const response = await axios.get('/api/grid/data');
```

---

## 🧪 Testing

### Login with Different Users

```
Admin:    admin / admin123
User:     user / user123  
Viewer:   viewer / viewer123
```

### Test Permissions

**Admin**:
- Access all pages
- See all menu items
- Can create, edit, delete

**User**:
- Can create records
- Can view grid
- Cannot access settings

**Viewer**:
- Can only view
- No create/edit/delete

---

## 🚀 Create New Module

### 1. Create Folder & Files
```bash
mkdir frontend/packages/reports
cd reports
```

### 2. Setup package.json
```json
{
  "name": "@enterprise/reports-module",
  "type": "module",
  "scripts": { "dev": "vite", "build": "vite build" }
}
```

### 3. Setup vite.config.ts
```typescript
federation({
  name: 'reportsModule',
  exposes: { './Reports': './src/Reports.tsx' },
  shared: ['react', 'react-dom', '@mui/material']
})
server: { port: 5176 }
```

### 4. Create Component
```typescript
import { useAuth } from '@enterprise/shell';

export const Reports = () => {
  const { user } = useAuth();
  return <div>Reports for {user.username}</div>;
};
```

### 5. Add to Host
In `shell/vite.config.ts`:
```typescript
remotes: {
  reportsModule: 'http://localhost:5176/assets/remoteEntry.js'
}
```

In `shell/src/App.tsx`:
```typescript
const Reports = lazy(() => import('reportsModule/Reports'));

<Route path="/reports" element={
  <ProtectedRoute>
    <Reports />
  </ProtectedRoute>
} />
```

### 6. Start
```bash
npm run dev  # Port 5176
```

Done! 🎉

---

## 🏭 Production Deployment

### Build All Modules
```bash
cd frontend/packages/shell && npm run build
cd ../grid-component && npm run build
cd ../forms-module && npm run build
cd ../auth-module && npm run build
```

### Update Production URLs
In `shell/vite.config.ts`:
```typescript
remotes: {
  gridComponent: 'https://cdn.yourdomain.com/grid/remoteEntry.js',
  formsModule: 'https://cdn.yourdomain.com/forms/remoteEntry.js',
  authModule: 'https://cdn.yourdomain.com/auth/remoteEntry.js',
}
```

### Deploy
1. Host → Main domain
2. Remotes → Separate CDNs
3. Rebuild host with prod URLs

---

## 🐛 Troubleshooting

### Module Not Loading
```
Check:
- Dev server running on correct port
- vite.config.ts remotes URLs correct
- Network tab for remoteEntry.js 404
- Browser console for errors
```

### Auth Token Issues
```
Check:
- localStorage has auth_tokens
- Token not expired (DevTools → Storage)
- CORS_ORIGINS includes all ports
- Backend running
```

### CORS Errors
```
Solution:
Add to backend .env:
CORS_ORIGINS=http://localhost:5173,http://localhost:5172,http://localhost:5174,http://localhost:5175

Restart backend
```

---

## 📚 Learn More

- [FRONTEND-SETUP.md](./FRONTEND-SETUP.md) - Complete setup guide
- [FRONTEND-MFE-SUMMARY.md](./FRONTEND-MFE-SUMMARY.md) - Architecture overview
- [docs/05-MFE-DESIGN.md](./docs/05-MFE-DESIGN.md) - Detailed design

---

## 📋 File Reference

### Host Shell
| File | Purpose |
|------|---------|
| `authService.ts` | JWT token management |
| `authStore.ts` | Zustand global state |
| `AuthContext.tsx` | Context provider |
| `ProtectedRoute.tsx` | Route guards |
| `LoginPage.tsx` | Login form |
| `DashboardLayout.tsx` | Main layout |
| `App.tsx` | Routes & modules |

### Remote Modules
| Module | Port | Component |
|--------|------|-----------|
| grid-component | 5172 | Grid.tsx |
| forms-module | 5174 | Forms.tsx |
| auth-module | 5175 | Auth.tsx |

---

## ✅ Checklist

- [ ] Backend running (port 8000)
- [ ] Shell installed & running (port 5173)
- [ ] Grid module running (port 5172)
- [ ] Forms module running (port 5174)
- [ ] Auth module running (port 5175)
- [ ] Can login with admin/admin123
- [ ] Can see grid data
- [ ] Can create records
- [ ] Can access settings
- [ ] Read documentation

---

## 🎯 Next Steps

1. **Start services** - Run all dev servers
2. **Test login** - Verify authentication works
3. **Explore modules** - Check each page
4. **Review code** - Understand the architecture
5. **Create module** - Build your own feature
6. **Deploy** - Push to production

---

## 💡 Key Concepts

### Module Federation
Load modules from different URLs as if they're local components

### Micro Frontend
Build large apps from small, independent pieces that can be developed and deployed separately

### Host-Controlled Auth
Single source of truth for authentication
Modules don't implement auth themselves

### Shared Dependencies
React, MUI, etc shared to avoid duplication
Single version across all modules

---

## 🎉 Ready to Go!

Everything is set up and ready to use:

✅ Complete auth system
✅ Multiple remote modules
✅ Type-safe throughout
✅ Production-ready
✅ Fully documented

**Start the dev servers and begin building!** 🚀

---

**Status**: ✅ Complete & Ready
**Date**: January 5, 2026
**Version**: 1.0.0

# 🚀 Quick Start - JavaScript Version

## Installation (2 minutes)

```bash
cd frontend
npm install --workspaces
```

## Start All Services (Open 5 Terminals)

### Terminal 1: Backend
```bash
cd backend/python-services
python -m uvicorn main:app --reload
# http://localhost:8000
```

### Terminal 2: Host Shell
```bash
cd frontend/packages/shell
npm run dev
# http://localhost:5173
```

### Terminal 3: Grid Module
```bash
cd frontend/packages/grid-component
npm run dev
# http://localhost:5172
```

### Terminal 4: Forms Module
```bash
cd frontend/packages/forms-module
npm run dev
# http://localhost:5174
```

### Terminal 5: Auth Module
```bash
cd frontend/packages/auth-module
npm run dev
# http://localhost:5175
```

## Login

Open http://localhost:5173

```
Username: admin
Password: admin123
```

## That's It! ✅

You're running a complete micro-frontend application with:
- ✅ Centralized authentication
- ✅ Multiple remote modules
- ✅ Full JavaScript (no TypeScript)
- ✅ Module Federation
- ✅ Production-ready code

## What You Can Do

- **Dashboard**: View grid data with search & pagination
- **Forms**: Create new records
- **Settings**: View admin panel (admin only)
- **Logout**: Click user menu → Logout

## Key Files

```
frontend/packages/
├── shell/
│   ├── src/services/authService.js        # Auth logic
│   ├── src/stores/authStore.js            # State management
│   ├── src/contexts/AuthContext.jsx       # Auth provider
│   ├── src/components/ProtectedRoute.jsx  # Route guards
│   ├── src/pages/LoginPage.jsx            # Login page
│   ├── src/App.jsx                        # Main app
│   └── vite.config.js                     # Config
├── grid-component/
│   ├── src/components/Grid.jsx
│   └── vite.config.js
├── forms-module/
│   ├── src/components/Forms.jsx
│   └── vite.config.js
└── auth-module/
    ├── src/components/Auth.jsx
    └── vite.config.js
```

## Using Auth in Your Code

```javascript
import { useAuth } from '@enterprise/shell/contexts/AuthContext';

export const MyComponent = () => {
  const { user, hasPermission, getAxiosInstance } = useAuth();

  // Check permission
  if (!hasPermission('delete')) {
    return <div>No permission</div>;
  }

  // Use API (token auto-included)
  const axios = getAxiosInstance();
  axios.get('/api/grid/data');

  return <div>Hello {user.full_name}</div>;
};
```

## Test Different Users

```
Admin:    admin / admin123
User:     user / user123
Viewer:   viewer / viewer123
```

## Next Steps

1. ✅ Run all services
2. ✅ Login and explore
3. ✅ Review source code
4. ✅ Create your module
5. ✅ Deploy to production

## Documentation

- [JAVASCRIPT-CONVERSION.md](./JAVASCRIPT-CONVERSION.md) - Full conversion details
- [FRONTEND-SETUP.md](./FRONTEND-SETUP.md) - Complete frontend guide
- [FRONTEND-MFE-SUMMARY.md](./FRONTEND-MFE-SUMMARY.md) - Architecture overview
- [docs/05-MFE-DESIGN.md](./docs/05-MFE-DESIGN.md) - Detailed design

## Issues?

**Module not loading**:
- Check dev server is running on correct port
- Check vite.config.js remotes URLs
- Check browser Network tab

**Auth not working**:
- Check localStorage (DevTools → Application → Storage)
- Verify CORS_ORIGINS in backend .env
- Restart backend

**Port already in use**:
```bash
# Kill process using port
# Windows
netstat -ano | findstr :5173
taskkill /PID [PID] /F
```

---

**Status**: ✅ Ready to Run
**All Files**: JavaScript (.js and .jsx)
**Features**: 100% Preserved

**Happy coding!** 🎉

# 🚀 QUICK START CARD

## Copy-Paste These Commands Now

Open **5 PowerShell terminals** and run these commands in order:

---

## Terminal 1: Backend (Already Running - Optional Restart)

```powershell
cd c:\workspace\python\learning\enterprise-grid-platform\backend\python-services
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

---

## Terminal 2: Host Shell (Port 5173) ⭐ START THIS FIRST

```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
cd c:\workspace\python\learning\enterprise-grid-platform\frontend\packages\shell
npm run dev
```

---

## Terminal 3: Grid Module (Port 5172)

```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
cd c:\workspace\python\learning\enterprise-grid-platform\frontend\packages\grid-component
npm run dev
```

---

## Terminal 4: Forms Module (Port 5174)

```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
cd c:\workspace\python\learning\enterprise-grid-platform\frontend\packages\forms-module
npm run dev
```

---

## Terminal 5: Auth Module (Port 5175)

```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
cd c:\workspace\python\learning\enterprise-grid-platform\frontend\packages\auth-module
npm run dev
```

---

## Then Open Browser

```
http://localhost:5173
```

---

## Login

```
Username: admin
Password: admin123
```

---

## Expected Output in Each Terminal

### Backend
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Frontend Modules
```
  VITE v5.x.x  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  Press h to show help
```

---

## Check All Services Running

| Terminal | Service | Port | Status |
|----------|---------|------|--------|
| 1 | Backend | 8000 | "complete" ✅ |
| 2 | Host | 5173 | "ready" ✅ |
| 3 | Grid | 5172 | "ready" ✅ |
| 4 | Forms | 5174 | "ready" ✅ |
| 5 | Auth | 5175 | "ready" ✅ |

---

## Success When

✅ All terminals show "ready" or "running"
✅ Browser opens http://localhost:5173
✅ Login page appears
✅ Login works with admin/admin123
✅ Dashboard displays
✅ No 404 errors
✅ No red errors in console (F12)

---

## Done! 🎉

You now have a fully functional enterprise grid platform running with:
- ✅ Python FastAPI backend
- ✅ JavaScript micro-frontend with 4 modules
- ✅ Host-controlled authentication
- ✅ Database integration
- ✅ 15+ API endpoints

**Happy coding!** 🚀

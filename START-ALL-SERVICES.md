# 🚀 START ALL SERVICES - Quick Reference

**Everything is installed and ready to go!** Just copy-paste these commands into 5 PowerShell terminals.

---

## Setup (Run Once First)

If `npm` command isn't recognized, run this first:
```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
```

Then npm will work in all terminals below.

---

## Terminal 1️⃣: Backend (FastAPI)

```powershell
cd c:\workspace\python\learning\enterprise-grid-platform\backend\python-services
python -m uvicorn main:app --reload
```

**Expected output**:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

**Backend URL**: http://localhost:8000
**API Docs**: http://localhost:8000/docs

---

## Terminal 2️⃣: Host Shell (Port 5173)

```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
cd c:\workspace\python\learning\enterprise-grid-platform\frontend\packages\shell
npm run dev
```

**Expected output**:
```
  VITE v5.x.x  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  Press h to show help
```

**Host URL**: http://localhost:5173

---

## Terminal 3️⃣: Grid Component (Port 5172)

```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
cd c:\workspace\python\learning\enterprise-grid-platform\frontend\packages\grid-component
npm run dev
```

**Expected output**:
```
  VITE v5.x.x  ready in XXX ms

  ➜  Local:   http://localhost:5172/
```

**Grid URL**: http://localhost:5172

---

## Terminal 4️⃣: Forms Module (Port 5174)

```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
cd c:\workspace\python\learning\enterprise-grid-platform\frontend\packages\forms-module
npm run dev
```

**Expected output**:
```
  VITE v5.x.x  ready in XXX ms

  ➜  Local:   http://localhost:5174/
```

**Forms URL**: http://localhost:5174

---

## Terminal 5️⃣: Auth Module (Port 5175)

```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
cd c:\workspace\python\learning\enterprise-grid-platform\frontend\packages\auth-module
npm run dev
```

**Expected output**:
```
  VITE v5.x.x  ready in XXx ms

  ➜  Local:   http://localhost:5175/
```

**Auth URL**: http://localhost:5175

---

## ✨ Once All Services Are Running

### Open Your Application
```
http://localhost:5173
```

### Login with Test Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | admin123 |
| User | user | user123 |
| Viewer | viewer | viewer123 |

### What You'll See

1. **Login Page** (http://localhost:5173)
2. **Dashboard** with:
   - Navigation menu
   - Grid data table
   - Forms
   - Admin settings
3. **Integrated Modules** (auto-loaded):
   - Grid (http://localhost:5172)
   - Forms (http://localhost:5174)
   - Auth Admin (http://localhost:5175)

---

## 🔍 Verify Everything Works

### ✅ Checklist

- [ ] Backend running at http://localhost:8000
- [ ] Host shell running at http://localhost:5173
- [ ] Grid module running at http://localhost:5172
- [ ] Forms module running at http://localhost:5174
- [ ] Auth module running at http://localhost:5175
- [ ] Can access http://localhost:5173 in browser
- [ ] Can login with admin/admin123
- [ ] Can see grid data
- [ ] Can create forms
- [ ] Can access admin settings

---

## 🛠️ Troubleshooting

### Port Already in Use

**Error**: "Port 5173 is already in use"

**Solution**:
```powershell
# Find process using port
Get-NetTCPConnection -LocalPort 5173 -ErrorAction SilentlyContinue | Select-Object OwningProcess

# Kill the process
Stop-Process -Id <PID> -Force
```

### Node/npm Not Found

**Error**: "npm is not recognized"

**Solution**:
```powershell
$env:PATH = "C:\nodejs\node-v20.11.0-win-x64;" + $env:PATH
npm --version  # Should work now
```

### Backend Connection Error

**Error**: "Failed to connect to backend" or CORS error

**Solution**:
1. Check backend is running on http://localhost:8000
2. Check CORS_ORIGINS in backend config includes:
   - http://localhost:5173
   - http://localhost:5172
   - http://localhost:5174
   - http://localhost:5175
3. Restart backend if needed

### Module Not Loading

**Error**: "Failed to load remote module" or module missing

**Solution**:
1. Check all 5 services are running
2. Check browser console for errors
3. Verify all ports (5172, 5174, 5175) are accessible
4. Try hard refresh (Ctrl+Shift+R)

---

## 📚 More Information

- **Setup Guide**: [NODE-JS-SETUP-GUIDE.md](./NODE-JS-SETUP-GUIDE.md)
- **Project Summary**: [TYPESCRIPT-TO-JS-COMPLETE.md](./TYPESCRIPT-TO-JS-COMPLETE.md)
- **Frontend Setup**: [FRONTEND-SETUP.md](./FRONTEND-SETUP.md)
- **Backend Setup**: [PYTHON-BACKEND-SETUP.md](./PYTHON-BACKEND-SETUP.md)
- **Architecture**: [FRONTEND-MFE-SUMMARY.md](./FRONTEND-MFE-SUMMARY.md)

---

## ✅ Quick Start Summary

1. **Open 5 PowerShell terminals**
2. **Copy-paste one command in each** (above)
3. **Wait for "ready" messages** in each terminal
4. **Open browser** to http://localhost:5173
5. **Login** with admin/admin123
6. **Done!** 🎉

---

**Everything is ready. Happy developing!** 🚀

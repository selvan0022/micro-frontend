# 🚀 Running the Enterprise Grid Platform - Complete Setup Guide

## Overview

The Enterprise Grid Platform Python Backend is now **production-ready**. This guide shows you how to run it.

## ⚡ Quick Start (Recommended)

### Windows
```batch
cd backend\python-services
startup.bat
```

### Linux/Mac
```bash
cd backend/python-services
bash startup.sh
```

This will:
1. ✅ Create virtual environment
2. ✅ Install all dependencies
3. ✅ Initialize the database
4. ✅ Start the server

Then visit: **http://localhost:8000/api/docs**

---

## 📋 Manual Setup (Step by Step)

### 1. Prerequisites

**Check Python Installation**
```bash
python --version
# Should be 3.8 or higher
```

**Install PostgreSQL** (optional - SQLite in-memory works for demo)
```bash
# Windows: Download from https://www.postgresql.org/download/windows/
# Mac: brew install postgresql
# Linux: sudo apt-get install postgresql
```

### 2. Navigate to Backend Directory
```bash
cd backend/python-services
```

### 3. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 4. Copy Environment File
```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

**Optional**: Edit `.env` if using PostgreSQL:
```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/enterprise_grid
```

### 5. Install Dependencies
```bash
pip install -r requirements.txt
```

### 6. Initialize Database
```bash
python scripts/init_db.py
```

You should see:
```
================================
DATABASE INITIALIZED SUCCESSFULLY
================================
Default Credentials (if using database mode):
  - admin / admin123 (admin role)
  - user / user123 (user role)
  - viewer / viewer123 (viewer role)
```

### 7. Start the Server
```bash
# Option 1: Direct run
python main.py

# Option 2: With Uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

---

## 🌐 Access the Application

Once running, visit:

| Resource | URL | Purpose |
|----------|-----|---------|
| **API Docs** | http://localhost:8000/api/docs | Interactive Swagger UI |
| **ReDoc** | http://localhost:8000/api/redoc | Alternative documentation |
| **Health Check** | http://localhost:8000/health | Check server status |
| **Root Endpoint** | http://localhost:8000/ | API information |

---

## 🧪 Test the API

### 1. Login (Get Token)

**Using Swagger UI:**
1. Go to http://localhost:8000/api/docs
2. Click "Authorize" button
3. Use credentials:
   - **Username**: `admin`
   - **Password**: `admin123`
4. Click "Authorize"

**Using curl:**
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 2. Get Grid Data

**Using curl:**
```bash
curl -X GET "http://localhost:8000/api/grid/data?page=1&page_size=10" \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>"
```

**Using Swagger UI:**
1. Click on "GET /api/grid/data"
2. Click "Try it out"
3. Click "Execute"

### 3. Export Grid Data

**Using curl:**
```bash
curl -X POST "http://localhost:8000/api/export/grid" \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"format":"csv"}' \
  -o grid_export.csv
```

**Available formats:**
- `csv` - Comma-separated values
- `json` - JSON format
- `xml` - XML format
- `excel` - Excel spreadsheet (.xlsx)

### 4. Get Grid Statistics

**Using curl:**
```bash
curl -X GET "http://localhost:8000/api/grid/statistics" \
  -H "Authorization: Bearer <YOUR_ACCESS_TOKEN>"
```

---

## 🐳 Docker Setup

### Using Docker Compose (Recommended for Production)

```bash
# From project root
docker-compose up -d
```

This starts:
- ✅ PostgreSQL database
- ✅ Python FastAPI backend
- ✅ Redis cache (optional)

Check status:
```bash
docker-compose ps
docker-compose logs -f python-backend
```

Access the API:
- API: http://localhost:8000/api/docs
- Database: localhost:5432

Stop:
```bash
docker-compose down
```

### Using Docker Directly

```bash
# Build image
docker build -f backend/python-services/Dockerfile -t grid-backend .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/enterprise_grid \
  grid-backend
```

---

## 📊 Demo Scenarios

### Scenario 1: View Sample Grid Data

1. Login with `admin` / `admin123`
2. GET `/api/grid/data` to see sample data
3. Filter by category: `/api/grid/data?category=Sales`
4. Get statistics: `/api/grid/statistics`

Expected: 15 sample grid items pre-loaded

### Scenario 2: Create and Update Data

1. Login
2. POST `/api/grid/data` with:
```json
{
  "name": "New Item",
  "description": "Test item",
  "value": 10000.00,
  "category": "Sales",
  "status": "active"
}
```
3. Update with PUT `/api/grid/data/{id}`
4. Delete with DELETE `/api/grid/data/{id}`

### Scenario 3: Export Data

1. Login
2. POST `/api/export/grid` with format: `csv`, `json`, `xml`, or `excel`
3. Browser downloads file automatically

### Scenario 4: User Roles

Test different user access levels:

| User | Password | Permissions |
|------|----------|-------------|
| admin | admin123 | All operations |
| user | user123 | Read, Create, Export |
| viewer | viewer123 | Read only |

Try accessing with each user to see RBAC in action.

---

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Kill process on port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac:
lsof -i :8000
kill -9 <PID>
```

### Database Connection Error
```bash
# Check PostgreSQL is running
# Update DATABASE_URL in .env
# Re-run: python scripts/init_db.py
```

### Module Not Found Error
```bash
# Ensure virtual environment is activated
# Reinstall dependencies:
pip install -r requirements.txt
```

### Permission Denied (startup.sh)
```bash
chmod +x startup.sh
bash startup.sh
```

---

## 📈 Performance Tips

1. **Use PostgreSQL** for production (not SQLite)
2. **Enable Caching**: Set `ENABLE_CACHING=True` in `.env`
3. **Increase Workers**: `gunicorn main:app --workers 4`
4. **Database Connection Pooling**: Configured by default
5. **Pagination**: Always paginate large result sets

---

## 🔐 Security Checklist

Before deploying to production:

- [ ] Change `SECRET_KEY` in `.env`
- [ ] Set `DEBUG=False`
- [ ] Use `ENVIRONMENT=production`
- [ ] Update CORS origins
- [ ] Use strong PostgreSQL password
- [ ] Enable HTTPS (use reverse proxy)
- [ ] Change default user passwords
- [ ] Implement rate limiting

---

## 📝 API Examples

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### List Grid Data
```bash
curl http://localhost:8000/api/grid/data?page=1 \
  -H "Authorization: Bearer TOKEN"
```

### Get Categories
```bash
curl http://localhost:8000/api/grid/categories \
  -H "Authorization: Bearer TOKEN"
```

### Export to CSV
```bash
curl -X POST http://localhost:8000/api/export/grid \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"format":"csv"}' \
  --output data.csv
```

### Get Statistics
```bash
curl http://localhost:8000/api/grid/statistics \
  -H "Authorization: Bearer TOKEN"
```

---

## 📚 Next Steps

1. **Integrate Frontend**: Connect your React MFE to these APIs
2. **Deploy Java Service**: Set up the Java Spring Boot backend
3. **Configure CI/CD**: GitHub Actions for automated testing
4. **Monitor**: Set up logging and monitoring (ELK Stack)
5. **Scale**: Run multiple instances behind load balancer

---

## 🆘 Need Help?

- **API Docs**: http://localhost:8000/api/docs
- **Project Docs**: See `/docs` folder
- **Backend Code**: `backend/python-services/`
- **Configuration**: `backend/python-services/.env`

---

## ✅ What's Included

✅ FastAPI application with async/await  
✅ SQLAlchemy ORM with PostgreSQL  
✅ JWT authentication & RBAC  
✅ Grid CRUD operations  
✅ Multiple export formats  
✅ Database initialization script  
✅ Docker & Docker Compose  
✅ Comprehensive error handling  
✅ Request logging & audit trail  
✅ Auto-generated API documentation  

---

**You're all set! 🎉 Start the server and visit http://localhost:8000/api/docs**

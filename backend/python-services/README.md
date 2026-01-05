# Enterprise Grid Platform - Python Backend

Complete production-ready FastAPI backend for the Enterprise Grid Platform.

## Features

✅ **Authentication & Authorization**
- JWT-based authentication
- Role-based access control (RBAC)
- Support for database or JSON-based auth
- Token refresh mechanism
- Audit logging

✅ **Grid Data Management**
- CRUD operations for grid data
- Advanced filtering and sorting
- Pagination support
- Full-text search
- Statistics and analytics

✅ **Export Functionality**
- Multiple export formats: CSV, JSON, XML, Excel
- Asynchronous export processing
- Export history tracking
- Customizable export parameters

✅ **Database**
- SQLAlchemy ORM with async support
- PostgreSQL database
- Comprehensive data models
- Indexed queries for performance

✅ **API Documentation**
- Auto-generated OpenAPI/Swagger docs
- Pydantic schema validation
- Comprehensive endpoint documentation

## Quick Start

### Prerequisites
- Python 3.8+
- PostgreSQL (or SQLite for development)
- pip or pip3

### Installation

**Windows:**
```bash
startup.bat
```

**Linux/Mac:**
```bash
bash startup.sh
```

### Manual Setup

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Initialize database
python3 scripts/init_db.py

# Start server
python3 main.py
```

## Configuration

Configuration is managed through environment variables in `.env` file:

```env
# Application
APP_NAME=Enterprise Grid Platform
DEBUG=True
ENVIRONMENT=development

# Database
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/enterprise_grid

# JWT
SECRET_KEY=your-super-secret-key-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Authentication Mode
AUTH_MODE=database  # or 'json'

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:3001"]
```

## Default Credentials

When using database auth mode:

| User | Password | Role |
|------|----------|------|
| admin | admin123 | Admin |
| user | user123 | User |
| viewer | viewer123 | Viewer |

## API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI JSON**: http://localhost:8000/api/openapi.json

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login and get tokens
- `POST /api/auth/refresh` - Refresh access token
- `POST /api/auth/logout` - Logout and revoke token
- `GET /api/auth/me` - Get current user info

### Grid Data
- `GET /api/grid/data` - List grid data with filters
- `GET /api/grid/data/{id}` - Get single item
- `POST /api/grid/data` - Create new item
- `PUT /api/grid/data/{id}` - Update item
- `DELETE /api/grid/data/{id}` - Delete item
- `GET /api/grid/categories` - Get all categories
- `GET /api/grid/statistics` - Get grid statistics

### Export
- `POST /api/export/grid` - Export grid data
- `GET /api/export/formats` - Get available formats
- `GET /api/export/status/{id}` - Get export status

### Health
- `GET /health` - Health check
- `GET /` - API info

## Database Schema

Tables created:
- `users` - User accounts
- `roles` - User roles
- `permissions` - Permission definitions
- `user_roles` - User-role associations
- `role_permissions` - Role-permission associations
- `grid_data` - Grid data records
- `grid_exports` - Export history
- `refresh_tokens` - JWT refresh tokens
- `audit_logs` - System audit logs

## Project Structure

```
backend/python-services/
├── main.py                 # Main FastAPI application
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
├── startup.bat            # Windows startup script
├── startup.sh             # Linux/Mac startup script
├── app/
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── database.py        # Database setup
│   ├── models.py          # SQLAlchemy models
│   ├── schemas.py         # Pydantic schemas
│   ├── auth.py            # Authentication utilities
│   ├── routes/            # API route handlers
│   │   ├── auth.py        # Authentication routes
│   │   ├── grid.py        # Grid data routes
│   │   └── export.py      # Export routes
│   ├── services/          # Business logic
│   │   ├── auth_service.py      # Auth service
│   │   ├── grid_service.py      # Grid service
│   │   └── export_service.py    # Export service
│   └── middleware/        # Custom middleware
└── scripts/
    └── init_db.py         # Database initialization
```

## Testing

Run the API tests:

```bash
pytest tests/ -v
```

## Production Deployment

### Environment Setup
```bash
# Update .env for production
ENVIRONMENT=production
DEBUG=False
SECRET_KEY=<strong-secret-key>
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/grid_db
```

### Run with Gunicorn
```bash
pip install gunicorn
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker
```bash
docker build -t grid-backend .
docker run -p 8000:8000 grid-backend
```

## Performance Considerations

- Database connection pooling enabled
- Async/await for non-blocking operations
- Indexed database queries for fast filtering
- Pagination support for large datasets
- CORS middleware for cross-origin requests

## Security

- Password hashing with bcrypt
- JWT token-based authentication
- Role-based access control
- Input validation with Pydantic
- SQL injection prevention with SQLAlchemy ORM
- HTTPS ready (use reverse proxy in production)
- Audit logging of all operations

## License

Proprietary - Enterprise Grid Platform

## Support

For issues or questions, refer to the main project documentation in `/docs`.

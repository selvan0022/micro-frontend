# High-Level Architecture Overview

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FRONTEND LAYER                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐ │
│  │   Shell/Host     │  │  Grid Component  │  │  Auth Module     │ │
│  │  (React)         │  │  (React)         │  │  (React)         │ │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘ │
│                                                                     │
│  ┌──────────────────┐  ┌──────────────────┐                       │
│  │  Forms Module    │  │  UI Components   │                       │
│  │  (React)         │  │  Library         │                       │
│  └──────────────────┘  └──────────────────┘                       │
│                                                                     │
│  ┌────────────────────────────────────────────────────────────┐   │
│  │     Config Service (Feature Flags, UI Config)              │   │
│  └────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
                           ↓ HTTP/REST API
┌─────────────────────────────────────────────────────────────────────┐
│                      API GATEWAY / LOAD BALANCER                    │
└─────────────────────────────────────────────────────────────────────┘
                     ↓                                ↓
        ┌─────────────────────────┐    ┌─────────────────────────┐
        │   JAVA BACKEND          │    │   PYTHON BACKEND        │
        │   (Spring Boot)          │    │   (FastAPI)             │
        ├─────────────────────────┤    ├─────────────────────────┤
        │ ┌─────────────────────┐ │    │ ┌─────────────────────┐ │
        │ │ Auth Service        │ │    │ │ Export Service      │ │
        │ │ (JWT, RBAC)         │ │    │ │ (Excel, CSV, PDF)   │ │
        │ └─────────────────────┘ │    │ └─────────────────────┘ │
        │ ┌─────────────────────┐ │    │ ┌─────────────────────┐ │
        │ │ Grid Service        │ │    │ │ Integration Service │ │
        │ │ (Data, Filters)     │ │    │ │ (3rd party APIs)    │ │
        │ └─────────────────────┘ │    │ └─────────────────────┘ │
        │ ┌─────────────────────┐ │    │ ┌─────────────────────┐ │
        │ │ Configuration Svc   │ │    │ │ Report Generator    │ │
        │ │ (Feature Flags)     │ │    │ │ (PDF, XML)          │ │
        │ └─────────────────────┘ │    │ └─────────────────────┘ │
        │ ┌─────────────────────┐ │    │ ┌─────────────────────┐ │
        │ │ Business Logic Svc  │ │    │ │ Notification Svc    │ │
        │ └─────────────────────┘ │    │ └─────────────────────┘ │
        │                         │    │                         │
        └─────────────────────────┘    └─────────────────────────┘
                   ↓                              ↓
        ┌──────────────────────────────────────────────────────┐
        │  POSTGRES DATABASE (All Services)                    │
        │  ├── Users & Roles (Auth)                           │
        │  ├── Configuration (Feature Flags)                  │
        │  ├── Grid Data & Metadata                           │
        │  └── Audit & Logging                                │
        └──────────────────────────────────────────────────────┘
                           ↓
        ┌──────────────────────────────────────────────────────┐
        │  FILE SYSTEM / OBJECT STORAGE                        │
        │  ├── Document Storage                               │
        │  ├── Export Cache                                   │
        │  └── Temp Files                                     │
        └──────────────────────────────────────────────────────┘
```

## Key Architecture Principles

### 1. **Micro Front-End Architecture (MFE)**
- Independent deployable modules
- Shell application acts as container/host
- Modules communicate via custom events and shared state
- Webpack module federation for code sharing

### 2. **Backend Service Separation**
- **Java (Spring Boot)**: Core business logic, authentication, grid operations
- **Python (FastAPI)**: Lightweight services, file exports, integrations
- Both are independently scalable
- Service-to-service communication via REST APIs

### 3. **Configuration-Driven Behavior**
- Feature flags control functionality
- UI behavior defined in configuration
- Column definitions, grid settings, auth mode controlled via config
- Zero-code changes for feature toggles

### 4. **Stateless Services**
- All services are horizontally scalable
- Session state stored in database/cache
- No sticky sessions required
- Enables cloud deployment

## Data Flow Examples

### Authentication Flow (DB Mode)
```
User Input → Auth Module (Frontend)
    ↓
REST API to Auth Service (Java)
    ↓
Validate against PostgreSQL
    ↓
Generate JWT Token
    ↓
Return Token & Store in localStorage
    ↓
Include Token in subsequent API calls
```

### Grid Data Retrieval
```
User requests grid data
    ↓
Grid Component → API Gateway
    ↓
Java Grid Service receives request
    ↓
Apply config-based filters, sorting, pagination
    ↓
Query PostgreSQL
    ↓
Return formatted response
    ↓
Display in grid with dynamic columns based on config
```

### Export Flow
```
User clicks Export → Select Format (Excel/CSV/PDF/XML)
    ↓
Frontend sends data + format preference
    ↓
API Gateway routes to Python Export Service
    ↓
Process data transformation
    ↓
Generate file
    ↓
Store in file system/object storage
    ↓
Return download link
```

## Deployment Architecture

### Development
- Docker Compose for local stack
- Single machine setup
- All services on localhost with different ports

### Production
- Kubernetes orchestration
- Java backend: 3+ replicas, auto-scaling
- Python backend: 2+ replicas, auto-scaling
- Load balancer (Nginx/HAProxy)
- PostgreSQL with replication
- Redis for caching/session

## Resilience & Reliability

- API retries with exponential backoff
- Circuit breakers for inter-service calls
- Graceful error handling and fallbacks
- Comprehensive logging and monitoring
- Backup and disaster recovery strategy

## Security Considerations

- HTTPS/TLS for all communications
- JWT token-based authentication
- RBAC for authorization
- Input validation at all layers
- SQL injection prevention (parameterized queries)
- CORS policy configuration
- Rate limiting and DDoS protection

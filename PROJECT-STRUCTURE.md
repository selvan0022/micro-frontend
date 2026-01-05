# Project Structure Overview

## Complete Directory Tree

```
enterprise-grid-platform/
│
├── frontend/
│   ├── packages/
│   │   ├── shell/                          # Host/Container application
│   │   │   ├── src/
│   │   │   │   ├── index.tsx
│   │   │   │   ├── App.tsx
│   │   │   │   ├── components/
│   │   │   │   │   ├── Layout.tsx
│   │   │   │   │   ├── Header.tsx
│   │   │   │   │   └── Sidebar.tsx
│   │   │   │   ├── hooks/
│   │   │   │   │   └── useAppStore.ts
│   │   │   │   ├── store/
│   │   │   │   │   └── appStore.ts
│   │   │   │   ├── config/
│   │   │   │   │   ├── modules.ts
│   │   │   │   │   └── routes.ts
│   │   │   │   └── utils/
│   │   │   │       └── moduleLoader.ts
│   │   │   ├── webpack.config.js           # Module Federation setup
│   │   │   ├── package.json
│   │   │   └── tsconfig.json
│   │   │
│   │   ├── grid-component/                 # Advanced data grid
│   │   │   ├── src/
│   │   │   │   ├── index.ts               # Entry point for MFE
│   │   │   │   ├── components/
│   │   │   │   │   ├── Grid/
│   │   │   │   │   │   ├── Grid.tsx
│   │   │   │   │   │   ├── GridHeader.tsx
│   │   │   │   │   │   ├── GridBody.tsx
│   │   │   │   │   │   ├── FilterPanel.tsx
│   │   │   │   │   │   └── ExportMenu.tsx
│   │   │   │   │   └── Column/
│   │   │   │   │       └── ColumnVisibility.tsx
│   │   │   │   ├── hooks/
│   │   │   │   │   ├── useGridData.ts
│   │   │   │   │   ├── useGridFiltering.ts
│   │   │   │   │   ├── useGrouping.ts
│   │   │   │   │   ├── usePagination.ts
│   │   │   │   │   ├── useVirtualization.ts
│   │   │   │   │   └── useExport.ts
│   │   │   │   └── types/
│   │   │   │       └── grid.types.ts
│   │   │   ├── webpack.config.js
│   │   │   ├── package.json
│   │   │   └── tsconfig.json
│   │   │
│   │   ├── auth-module/                    # Authentication
│   │   │   ├── src/
│   │   │   │   ├── index.ts
│   │   │   │   ├── pages/
│   │   │   │   │   ├── LoginPage.tsx
│   │   │   │   │   ├── RegisterPage.tsx
│   │   │   │   │   ├── ForgotPasswordPage.tsx
│   │   │   │   │   └── ProfilePage.tsx
│   │   │   │   ├── components/
│   │   │   │   │   ├── ProtectedRoute.tsx
│   │   │   │   │   └── PermissionCheck.tsx
│   │   │   │   ├── hooks/
│   │   │   │   │   └── useAuth.ts
│   │   │   │   └── services/
│   │   │   │       └── authService.ts
│   │   │   ├── webpack.config.js
│   │   │   ├── package.json
│   │   │   └── tsconfig.json
│   │   │
│   │   ├── forms-module/                   # Reusable forms
│   │   │   ├── src/
│   │   │   │   ├── index.ts
│   │   │   │   ├── components/
│   │   │   │   │   ├── FormBuilder.tsx
│   │   │   │   │   ├── Input.tsx
│   │   │   │   │   ├── Select.tsx
│   │   │   │   │   ├── Checkbox.tsx
│   │   │   │   │   ├── TextArea.tsx
│   │   │   │   │   ├── RadioGroup.tsx
│   │   │   │   │   └── DatePicker.tsx
│   │   │   │   ├── hooks/
│   │   │   │   │   └── useForm.ts
│   │   │   │   └── validators/
│   │   │   │       └── formValidators.ts
│   │   │   ├── webpack.config.js
│   │   │   ├── package.json
│   │   │   └── tsconfig.json
│   │   │
│   │   └── ui-components/                  # Shared UI library
│   │       ├── src/
│   │       │   ├── index.ts
│   │       │   ├── components/
│   │       │   │   ├── Button.tsx
│   │       │   │   ├── Modal.tsx
│   │       │   │   ├── Toast.tsx
│   │       │   │   ├── Loading.tsx
│   │       │   │   ├── Card.tsx
│   │       │   │   ├── Pagination.tsx
│   │       │   │   ├── Tabs.tsx
│   │       │   │   └── Badge.tsx
│   │       │   ├── icons/
│   │       │   │   └── index.ts
│   │       │   └── styles/
│   │       │       └── index.css
│   │       ├── storybook/                  # Component documentation
│   │       │   └── stories/
│   │       ├── webpack.config.js
│   │       ├── package.json
│   │       └── tsconfig.json
│   │
│   ├── README.md                           # Frontend setup guide
│   ├── pnpm-workspace.yaml                 # Monorepo configuration
│   └── .env.example
│
├── backend/
│   ├── java-services/                      # Spring Boot microservices
│   │   ├── src/
│   │   │   └── main/
│   │   │       ├── java/
│   │   │       │   └── com/
│   │   │       │       └── enterprise/
│   │   │       │           ├── auth/
│   │   │       │           │   ├── controller/
│   │   │       │           │   │   └── AuthController.java
│   │   │       │           │   ├── service/
│   │   │       │           │   │   ├── AuthService.java
│   │   │       │           │   │   ├── JwtTokenProvider.java
│   │   │       │           │   │   └── PasswordEncoder.java
│   │   │       │           │   ├── repository/
│   │   │       │           │   │   ├── UserRepository.java
│   │   │       │           │   │   └── RefreshTokenRepository.java
│   │   │       │           │   ├── model/
│   │   │       │           │   │   ├── User.java
│   │   │       │           │   │   └── Role.java
│   │   │       │           │   └── dto/
│   │   │       │           │       ├── LoginRequest.java
│   │   │       │           │       └── LoginResponse.java
│   │   │       │           ├── grid/
│   │   │       │           │   ├── controller/
│   │   │       │           │   │   └── GridController.java
│   │   │       │           │   ├── service/
│   │   │       │           │   │   └── GridDataService.java
│   │   │       │           │   ├── repository/
│   │   │       │           │   │   └── GridDataRepository.java
│   │   │       │           │   ├── model/
│   │   │       │           │   │   └── GridData.java
│   │   │       │           │   └── dto/
│   │   │       │           │       └── GridDataDTO.java
│   │   │       │           ├── export/
│   │   │       │           │   ├── service/
│   │   │       │           │   │   ├── ExportServiceFactory.java
│   │   │       │           │   │   ├── ExcelExportService.java
│   │   │       │           │   │   └── CsvExportService.java
│   │   │       │           │   └── dto/
│   │   │       │           │       └── GridExportRequest.java
│   │   │       │           ├── config/
│   │   │       │           │   ├── SecurityConfig.java
│   │   │       │           │   ├── AppProperties.java
│   │   │       │           │   └── CacheConfig.java
│   │   │       │           ├── exception/
│   │   │       │           │   ├── ApplicationException.java
│   │   │       │           │   ├── EntityNotFoundException.java
│   │   │       │           │   └── GlobalExceptionHandler.java
│   │   │       │           └── util/
│   │   │       │               └── JwtTokenUtil.java
│   │   │       └── resources/
│   │   │           ├── application.yml
│   │   │           ├── application-dev.yml
│   │   │           ├── application-prod.yml
│   │   │           └── logback.xml
│   │   ├── pom.xml
│   │   ├── Dockerfile
│   │   ├── README.md
│   │   └── mvnw
│   │
│   ├── python-services/                    # FastAPI services
│   │   ├── app/
│   │   │   ├── __init__.py
│   │   │   ├── main.py                     # FastAPI app initialization
│   │   │   ├── config.py                   # Configuration loading
│   │   │   ├── api/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth.py                 # Auth endpoints
│   │   │   │   ├── export.py               # Export endpoints
│   │   │   │   ├── grid.py                 # Grid data endpoints
│   │   │   │   └── health.py               # Health check endpoints
│   │   │   ├── services/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth_service.py
│   │   │   │   ├── export_service.py
│   │   │   │   └── grid_service.py
│   │   │   ├── models/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── user.py
│   │   │   │   ├── grid_data.py
│   │   │   │   └── export_job.py
│   │   │   ├── schemas/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth.py
│   │   │   │   ├── grid.py
│   │   │   │   └── export.py
│   │   │   ├── database/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── db.py                   # Database connection
│   │   │   │   └── session.py
│   │   │   ├── middleware/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── auth_middleware.py
│   │   │   │   └── logging_middleware.py
│   │   │   └── utils/
│   │   │       ├── __init__.py
│   │   │       ├── security.py
│   │   │       └── validators.py
│   │   ├── requirements.txt
│   │   ├── .env.example
│   │   ├── Dockerfile
│   │   ├── pytest.ini
│   │   ├── README.md
│   │   └── main.py
│   │
│   └── README.md                           # Backend overview
│
├── config/
│   ├── ui-config.json                      # Frontend configuration
│   ├── auth-config.json                    # Auth config (JSON mode)
│   ├── grid-config.json                    # Grid column definitions
│   ├── feature-flags.json                  # Feature toggles
│   └── README.md
│
├── database/
│   ├── schemas/
│   │   ├── 001-initial-schema.sql          # Initial database setup
│   │   ├── 002-add-feature-flags.sql       # Feature flags table
│   │   └── 003-add-grid-export.sql         # Export jobs table
│   ├── migrations/
│   │   └── README.md                       # Migration strategy
│   ├── docker-compose.yml                  # Local PostgreSQL setup
│   └── README.md
│
├── docs/
│   ├── 01-ARCHITECTURE.md                  # High-level architecture
│   ├── 02-TECHNOLOGY-STACK.md              # Tech choices & rationale
│   ├── 03-CONFIGURATION.md                 # Configuration management
│   ├── 04-AUTH-FLOW.md                     # Authentication flows
│   ├── 05-MFE-DESIGN.md                    # Micro front-end design
│   ├── 06-GRID-IMPLEMENTATION.md           # Grid features & implementation
│   ├── 07-EXPORT-STRATEGY.md               # Export functionality
│   ├── 08-DATABASE-SCHEMA.md               # Database design
│   ├── 09-DESIGN-PATTERNS.md               # Design patterns used
│   ├── 10-DEPLOYMENT.md                    # Deployment guide
│   └── 11-TROUBLESHOOTING.md               # Troubleshooting guide
│
├── docker-compose.yml                      # Complete local stack
├── .gitignore
├── .github/
│   └── workflows/
│       ├── frontend-ci.yml
│       ├── java-backend-ci.yml
│       └── python-backend-ci.yml
│
└── README.md                               # Project overview
```

## Key Files & Their Purposes

### Frontend
- `shell/src/index.tsx` - Entry point for host application
- `shell/webpack.config.js` - Module Federation configuration
- `packages/*/webpack.config.js` - Remote module configurations
- `config/ui-config.json` - Frontend feature flags and grid config

### Backend (Java)
- `pom.xml` - Maven dependencies and build configuration
- `src/main/resources/application.yml` - Spring Boot configuration
- `*Controller.java` - REST API endpoints
- `*Service.java` - Business logic
- `*Repository.java` - Data access layer

### Backend (Python)
- `app/main.py` - FastAPI application entry point
- `app/config.py` - Configuration loading
- `app/api/` - API routes
- `app/services/` - Business logic
- `requirements.txt` - Python dependencies

### Database
- `schemas/001-initial-schema.sql` - Complete database setup
- `migrations/` - Database migration scripts

### Configuration
- `config/ui-config.json` - Frontend behavior configuration
- `config/auth-config.json` - User/role definitions (JSON mode)
- `config/grid-config.json` - Grid column definitions
- `config/feature-flags.json` - Feature toggles

## Development Setup

### Prerequisites
```bash
# Frontend
- Node.js 16+
- npm/yarn/pnpm

# Backend (Java)
- JDK 11+
- Maven 3.6+

# Backend (Python)
- Python 3.9+
- pip/pipenv

# Database
- PostgreSQL 12+

# Docker (optional)
- Docker & Docker Compose
```

### Quick Start

**1. Database Setup**
```bash
cd database
docker-compose up -d
psql -U postgres -d enterprise_grid < schemas/001-initial-schema.sql
```

**2. Frontend Setup**
```bash
cd frontend
pnpm install
pnpm --recursive run dev
# Runs all packages on different ports
```

**3. Java Backend Setup**
```bash
cd backend/java-services
mvn clean install
mvn spring-boot:run
# Server runs on http://localhost:8080
```

**4. Python Backend Setup**
```bash
cd backend/python-services
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
# Server runs on http://localhost:8000
```

## Configuration Hierarchy

1. **Environment Variables** (highest priority)
   - Database credentials, API keys
   - File: `.env`

2. **Configuration Files**
   - Application-specific settings
   - Files: `config/*.json`, `application.yml`, `config.yaml`

3. **Database Configuration** (runtime overrides)
   - Feature flags, dynamic settings
   - Table: `configuration`, `feature_flags`

4. **Defaults** (lowest priority)
   - Built-in defaults in code

## Deployment Architecture

### Local Development
- Single machine running all services
- Services communicate via `localhost`
- PostgreSQL in Docker container

### Production
- Kubernetes orchestration
- Separate deployments for each service
- Load balancer (Nginx/HAProxy)
- Cloud-hosted PostgreSQL with replication
- Redis for caching
- S3/Cloud storage for exports

## Monitoring & Logging

### Logging Stack
- Java: SLF4J + Logback
- Python: logging module
- Centralized: ELK Stack (Elasticsearch, Logstash, Kibana)

### Metrics
- Java: Spring Boot Actuator + Micrometer
- Python: Prometheus client library
- Visualization: Grafana

### Health Checks
- Each service exposes `/health` endpoint
- Kubernetes liveness/readiness probes
- Load balancer health checks

## API Documentation

- Java: Swagger/OpenAPI via `springdoc-openapi`
- Python: FastAPI auto-generated OpenAPI docs
- URLs:
  - Java: `http://localhost:8080/swagger-ui.html`
  - Python: `http://localhost:8000/docs`

## Testing Strategy

### Frontend
- Unit tests: Jest + React Testing Library
- E2E tests: Cypress or Playwright
- Component tests: Storybook

### Backend (Java)
- Unit tests: JUnit 5 + Mockito
- Integration tests: TestContainers
- API tests: REST Assured

### Backend (Python)
- Unit tests: pytest
- Integration tests: pytest-asyncio
- API tests: httpx

## CI/CD Pipeline

### Triggers
- On pull request: Run tests, lint, build
- On merge to main: Build, test, deploy staging
- On tag: Deploy to production

### Stages
1. **Code Quality**: Linting, SonarQube analysis
2. **Testing**: Unit, integration, E2E tests
3. **Build**: Docker image creation
4. **Registry**: Push to Docker registry
5. **Deployment**: Kubernetes rollout
6. **Smoke Tests**: Verify deployment

## Security Checklist

- [ ] HTTPS enabled in production
- [ ] JWT tokens with short expiry
- [ ] Password hashing (bcrypt) implemented
- [ ] SQL injection prevention (parameterized queries)
- [ ] CORS configured restrictively
- [ ] Rate limiting enabled
- [ ] Sensitive data not logged
- [ ] Secrets managed via vault
- [ ] Audit logging enabled
- [ ] Regular security audits scheduled

# Enterprise Grid Platform

A scalable, config-driven enterprise data grid solution with micro front-end architecture and dual backend support (Java & Python).

## Quick Start

### Prerequisites
- Node.js 16+ (Frontend)
- Java 11+ (Backend)
- Python 3.9+ (Backend)
- PostgreSQL 12+ (Database)
- Docker (Optional)

### Project Overview

**Micro Front-End Architecture** with independent deployable modules:
- Shell (Host Application)
- Grid Component
- Auth Module
- Forms Module
- UI Components Library

**Dual Backend Services**:
- Java Spring Boot: Core business logic, grid operations
- Python FastAPI: Lightweight services, integrations, exports

## Documentation

- [Architecture Overview](./docs/01-ARCHITECTURE.md)
- [Technology Stack](./docs/02-TECHNOLOGY-STACK.md)
- [Configuration Management](./docs/03-CONFIGURATION.md)
- [Authentication & Authorization Flow](./docs/04-AUTH-FLOW.md)
- [Micro Front-End Design](./docs/05-MFE-DESIGN.md)
- [Grid Implementation](./docs/06-GRID-IMPLEMENTATION.md)
- [Export Strategy](./docs/07-EXPORT-STRATEGY.md)
- [Database Schema](./docs/08-DATABASE-SCHEMA.md)
- [Design Patterns](./docs/09-DESIGN-PATTERNS.md)

## Directory Structure

```
enterprise-grid-platform/
├── frontend/                 # Micro Front-End applications
│   └── packages/
│       ├── shell/           # Host/Container application
│       ├── grid-component/  # Advanced data grid
│       ├── auth-module/     # Authentication UI
│       ├── forms-module/    # Reusable forms
│       └── ui-components/   # Shared components
├── backend/
│   ├── java-services/       # Spring Boot services
│   └── python-services/     # FastAPI services
├── config/                  # Configuration files
├── database/
│   ├── schemas/            # PostgreSQL schemas
│   └── migrations/         # Database migrations
├── docs/                   # Documentation
└── docker-compose.yml      # Local development setup
```

## Getting Started

### Backend Setup
See respective README files in:
- `backend/java-services/README.md`
- `backend/python-services/README.md`

### Frontend Setup
See `frontend/README.md`

### Database Setup
See `database/README.md`

## Architecture Highlights

### Scalability
- Stateless backend services
- Horizontal scaling support
- Load balancing ready
- Async processing for exports

### Security
- Role-based access control (RBAC)
- JWT token-based authentication
- Configurable auth modes (DB/JSON)
- API request validation

### Flexibility
- Feature flag system
- Configuration-driven UI
- Plugin-based architecture
- Multiple export formats

## License

Proprietary

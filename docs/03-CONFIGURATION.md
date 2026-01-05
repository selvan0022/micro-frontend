# Configuration Management Strategy

## Overview

The platform uses a multi-layered configuration approach enabling zero-code deployments through environment-specific and feature-based settings.

## Configuration Layers

### Layer 1: Environment Variables
- **Purpose**: Sensitive data, environment-specific URLs
- **Location**: `.env` files (git-ignored)
- **Examples**: Database credentials, API keys, service URLs

### Layer 2: Application Configuration Files
- **Frontend**: `config/ui-config.json`
- **Java Backend**: `application-{profile}.yml`
- **Python Backend**: `config.yaml`
- **Purpose**: Feature flags, default behavior, UI settings

### Layer 3: Database Configuration
- **Purpose**: Runtime configuration changes without deployment
- **Storage**: PostgreSQL `configuration` table
- **Access**: Through Configuration Service APIs

### Layer 4: Module-Specific Configuration
- **Purpose**: Micro front-end module settings
- **Storage**: Separate config per module in module federation

## Configuration Structure

### Frontend Configuration (`config/ui-config.json`)

```json
{
  "app": {
    "name": "Enterprise Grid Platform",
    "version": "1.0.0",
    "environment": "production"
  },
  "features": {
    "enableAdvancedFiltering": true,
    "enableGrouping": true,
    "enableExport": true,
    "enablePdfExport": true,
    "enableXmlExport": true,
    "enableRealTimeUpdates": false,
    "maxConcurrentRequests": 5
  },
  "auth": {
    "mode": "database",
    "tokenExpiryMinutes": 60,
    "refreshTokenExpiryDays": 7,
    "loginRedirectUrl": "/dashboard"
  },
  "grid": {
    "pageSize": 50,
    "enableVirtualization": true,
    "enableFrozenColumns": true,
    "enableColumnGrouping": true,
    "defaultSortField": "id",
    "defaultSortDirection": "asc"
  },
  "export": {
    "formats": ["excel", "csv", "pdf", "xml"],
    "maxRecordsPerExport": 100000,
    "enableAsync": true,
    "asyncTimeoutSeconds": 300
  },
  "columns": {
    "visibility": {
      "enableCheckbox": true,
      "persistUserPreferences": true
    }
  },
  "ui": {
    "theme": "light",
    "enableDarkMode": true,
    "iconLibrary": "material-icons"
  }
}
```

### Backend Configuration - Java (`application.yml`)

```yaml
spring:
  application:
    name: enterprise-grid-backend
  jpa:
    hibernate:
      ddl-auto: validate
    show-sql: false
    properties:
      hibernate:
        dialect: org.hibernate.dialect.PostgreSQLDialect
        format_sql: true
  datasource:
    url: jdbc:postgresql://${DB_HOST:localhost}:${DB_PORT:5432}/${DB_NAME:enterprise_grid}
    username: ${DB_USER}
    password: ${DB_PASSWORD}
  cache:
    type: redis
    redis:
      host: ${REDIS_HOST:localhost}
      port: ${REDIS_PORT:6379}

server:
  port: 8080
  servlet:
    context-path: /api

config:
  auth:
    mode: ${AUTH_MODE:database}
    jwtSecret: ${JWT_SECRET}
    jwtExpirationMs: 3600000
  features:
    enableAdvancedSearch: true
    enableDataExport: true
    enableAuditLogging: true
  grid:
    maxPageSize: 1000
    defaultPageSize: 50
  export:
    maxRecordsLimit: 100000
    supportedFormats:
      - excel
      - csv
      - xml
    asyncEnabled: true
```

### Backend Configuration - Python (`config.yaml`)

```yaml
app:
  name: enterprise-grid-services
  debug: false
  environment: production

database:
  url: postgresql://${DB_USER}:${DB_PASSWORD}@${DB_HOST}:${DB_PORT}/${DB_NAME}
  pool_size: 20
  max_overflow: 40
  echo: false

auth:
  mode: database
  jwt_secret_key: ${JWT_SECRET}
  algorithm: HS256
  token_expiry_minutes: 60
  refresh_token_expiry_days: 7

features:
  export_excel: true
  export_csv: true
  export_pdf: true
  export_xml: true
  async_export: true
  max_export_records: 100000

cache:
  backend: redis
  redis_url: redis://${REDIS_HOST}:${REDIS_PORT}
  default_ttl_seconds: 3600

logging:
  level: INFO
  format: json

api:
  base_url: http://localhost:8000
  cors_origins:
    - http://localhost:3000
    - http://localhost:3001
```

## Feature Flags

Feature flags control functionality without code changes. Stored in database for runtime updates.

### Database Schema

```sql
CREATE TABLE feature_flags (
  id UUID PRIMARY KEY,
  name VARCHAR(255) UNIQUE NOT NULL,
  description TEXT,
  enabled BOOLEAN NOT NULL DEFAULT false,
  environment VARCHAR(50) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

### Feature Flag Examples

| Flag Name | Purpose | Default |
|-----------|---------|---------|
| `ENABLE_ADVANCED_FILTERING` | Enable advanced column filters | true |
| `ENABLE_GROUP_BY` | Enable row/column grouping | true |
| `ENABLE_EXPORT_EXCEL` | Enable Excel export | true |
| `ENABLE_EXPORT_PDF` | Enable PDF export | false |
| `ENABLE_REAL_TIME_UPDATES` | Enable WebSocket updates | false |
| `ENABLE_AUDIT_LOGGING` | Enable audit trail | true |
| `MAX_GRID_ROWS_LIMIT` | Maximum rows returnable | 100000 |
| `ENABLE_OFFLINE_MODE` | Enable offline capability | false |

## Authentication Configuration

### Database Mode (Flag: AUTH_MODE=database)

```json
{
  "auth": {
    "mode": "database",
    "implementation": "PostgreSQL",
    "features": {
      "userManagement": true,
      "roleManagement": true,
      "auditLogging": true,
      "sessionManagement": true
    }
  }
}
```

### JSON Configuration Mode (Flag: AUTH_MODE=json)

Reads from `config/auth-config.json`:

```json
{
  "users": [
    {
      "username": "admin",
      "password": "hashed_password",
      "roles": ["ADMIN", "USER"],
      "permissions": ["read", "write", "export", "delete"]
    },
    {
      "username": "user1",
      "password": "hashed_password",
      "roles": ["USER"],
      "permissions": ["read", "export"]
    }
  ],
  "roles": {
    "ADMIN": {
      "permissions": ["read", "write", "delete", "export", "configure"]
    },
    "USER": {
      "permissions": ["read", "export"]
    },
    "VIEWER": {
      "permissions": ["read"]
    }
  }
}
```

## Grid Configuration

Grid behavior is fully configurable:

```json
{
  "gridConfig": {
    "columns": [
      {
        "id": "col_1",
        "name": "Employee ID",
        "dataType": "string",
        "width": 150,
        "visible": true,
        "filterable": true,
        "sortable": true,
        "frozen": true,
        "groupable": true
      },
      {
        "id": "col_2",
        "name": "Name",
        "dataType": "string",
        "width": 200,
        "visible": true,
        "filterable": true,
        "sortable": true,
        "frozen": false,
        "groupable": false
      },
      {
        "id": "col_3",
        "name": "Salary",
        "dataType": "number",
        "width": 120,
        "visible": true,
        "filterable": true,
        "sortable": true,
        "format": "currency"
      }
    ],
    "behavior": {
      "pagination": true,
      "pageSize": 50,
      "virtualization": true,
      "columnReordering": true,
      "rowSelection": true,
      "multiSelect": true
    },
    "filtering": {
      "enableAdvanced": true,
      "filterLayout": "inline",
      "operators": ["equals", "contains", "startsWith", "greaterThan", "lessThan"]
    },
    "grouping": {
      "enableGrouping": true,
      "groupHeaders": true,
      "groupSummary": true
    }
  }
}
```

## Export Configuration

```json
{
  "exportConfig": {
    "formats": {
      "excel": {
        "enabled": true,
        "features": ["styling", "formulas", "charts"],
        "maxRecords": 100000
      },
      "csv": {
        "enabled": true,
        "delimiter": ",",
        "encoding": "UTF-8",
        "includeHeaders": true,
        "maxRecords": 1000000
      },
      "pdf": {
        "enabled": true,
        "orientation": "landscape",
        "paperSize": "A4",
        "maxRecords": 10000,
        "includeTimestamp": true
      },
      "xml": {
        "enabled": true,
        "version": "1.0",
        "encoding": "UTF-8",
        "maxRecords": 100000
      }
    },
    "async": {
      "enabled": true,
      "timeoutSeconds": 300,
      "storageLocation": "/exports",
      "cleanupIntervalHours": 24,
      "retentionDays": 7
    }
  }
}
```

## Configuration Loading Priority

1. **Environment Variables** (Highest priority)
2. **Configuration Files** (application.yml, config.yaml, ui-config.json)
3. **Database Configuration** (Runtime overrides)
4. **Default Values** (Lowest priority)

## Configuration Access

### Frontend (React)

```typescript
import config from '@/config/ui-config.json';

const gridPageSize = config.grid.pageSize;
const authMode = config.auth.mode;
const exportFormats = config.export.formats;
```

### Backend (Java)

```java
@Configuration
@EnableConfigurationProperties(AppProperties.class)
public class ConfigLoader {
  
  @Autowired
  private AppProperties appProperties;
  
  public String getAuthMode() {
    return appProperties.getAuth().getMode();
  }
}
```

### Backend (Python)

```python
from app.config import settings

auth_mode = settings.auth.mode
export_enabled = settings.features.export_excel
max_records = settings.features.max_export_records
```

## Database Configuration Table

```sql
CREATE TABLE configuration (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  key VARCHAR(255) UNIQUE NOT NULL,
  value TEXT NOT NULL,
  value_type VARCHAR(50) NOT NULL, -- string, number, boolean, json
  description TEXT,
  environment VARCHAR(50) NOT NULL,
  updated_by VARCHAR(255),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

## Configuration API Endpoints (Java Backend)

```
GET  /api/config/all               - Fetch all configurations
GET  /api/config/{key}             - Get specific configuration
POST /api/config                   - Create/Update configuration
GET  /api/features/flags           - Get all feature flags
GET  /api/features/{flag}          - Get specific flag status
POST /api/features/{flag}/toggle   - Toggle feature flag
```

## Best Practices

1. **Never hardcode values** - Always use configuration
2. **Environment-specific configs** - Different settings per environment
3. **Version control configs** - Track changes in Git
4. **Encrypt sensitive data** - Use environment variables for secrets
5. **Document all flags** - Keep README of feature flags
6. **Central source of truth** - Database as runtime override authority
7. **Graceful defaults** - Always have sensible defaults
8. **Configuration caching** - Cache in-memory with TTL
9. **Hot reload support** - Allow config updates without restart
10. **Audit changes** - Log all configuration modifications

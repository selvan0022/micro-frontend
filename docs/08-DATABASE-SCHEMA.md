# Database Schema & Design

## Database Architecture

PostgreSQL is the single source of truth for all data. All services (Java and Python) access the same database.

## Schema Overview

```sql
-- Domain: Authentication & Authorization
-- Tables: users, roles, permissions, user_roles, role_permissions, refresh_tokens, audit_log

-- Domain: Configuration Management
-- Tables: configuration, feature_flags

-- Domain: Grid Data
-- Tables: grid_data, grid_metadata, grid_exports

-- Domain: System
-- Tables: sessions, notifications
```

## Complete Schema Definition

### 1. Users & Authentication

```sql
-- Users table
CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  username VARCHAR(255) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  first_name VARCHAR(255),
  last_name VARCHAR(255),
  is_active BOOLEAN NOT NULL DEFAULT true,
  is_locked BOOLEAN NOT NULL DEFAULT false,
  failed_login_attempts INT DEFAULT 0,
  last_login TIMESTAMP,
  locked_until TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  created_by VARCHAR(255),
  updated_by VARCHAR(255),
  CONSTRAINT users_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}$'),
  INDEX idx_users_username (username),
  INDEX idx_users_email (email),
  INDEX idx_users_is_active (is_active)
);

-- Roles table
CREATE TABLE roles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) UNIQUE NOT NULL,
  description TEXT,
  is_system_role BOOLEAN DEFAULT false,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_roles_name (name)
);

-- Permissions table
CREATE TABLE permissions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) UNIQUE NOT NULL,
  description TEXT,
  resource VARCHAR(255) NOT NULL,
  action VARCHAR(255) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_permissions_resource_action (resource, action),
  UNIQUE(resource, action)
);

-- User-Role mapping (many-to-many)
CREATE TABLE user_roles (
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  role_id UUID NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  assigned_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  assigned_by VARCHAR(255),
  PRIMARY KEY (user_id, role_id),
  INDEX idx_user_roles_user (user_id),
  INDEX idx_user_roles_role (role_id)
);

-- Role-Permission mapping (many-to-many)
CREATE TABLE role_permissions (
  role_id UUID NOT NULL REFERENCES roles(id) ON DELETE CASCADE,
  permission_id UUID NOT NULL REFERENCES permissions(id) ON DELETE CASCADE,
  granted_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  granted_by VARCHAR(255),
  PRIMARY KEY (role_id, permission_id),
  INDEX idx_role_permissions_role (role_id),
  INDEX idx_role_permissions_permission (permission_id)
);

-- Refresh tokens table
CREATE TABLE refresh_tokens (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  token_hash VARCHAR(255) NOT NULL UNIQUE,
  expires_at TIMESTAMP NOT NULL,
  revoked BOOLEAN NOT NULL DEFAULT false,
  revoked_at TIMESTAMP,
  revoked_by VARCHAR(255),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_refresh_tokens_user (user_id),
  INDEX idx_refresh_tokens_expires_at (expires_at),
  INDEX idx_refresh_tokens_revoked (revoked)
);

-- Session table (for stateful sessions if needed)
CREATE TABLE sessions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  session_data JSONB,
  ip_address VARCHAR(45),
  user_agent VARCHAR(500),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expires_at TIMESTAMP NOT NULL,
  INDEX idx_sessions_user (user_id),
  INDEX idx_sessions_expires_at (expires_at)
);

-- Audit log table
CREATE TABLE audit_log (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id),
  action VARCHAR(255) NOT NULL,
  resource_type VARCHAR(255),
  resource_id VARCHAR(255),
  old_values JSONB,
  new_values JSONB,
  ip_address VARCHAR(45),
  user_agent VARCHAR(500),
  status VARCHAR(50) DEFAULT 'SUCCESS', -- SUCCESS, FAILURE
  error_message TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_audit_log_user (user_id),
  INDEX idx_audit_log_action (action),
  INDEX idx_audit_log_created_at (created_at),
  INDEX idx_audit_log_resource (resource_type, resource_id)
);
```

### 2. Configuration Management

```sql
-- Global configuration table
CREATE TABLE configuration (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  key VARCHAR(255) UNIQUE NOT NULL,
  value TEXT NOT NULL,
  value_type VARCHAR(50) NOT NULL, -- string, number, boolean, json, array
  description TEXT,
  environment VARCHAR(50) NOT NULL, -- development, staging, production
  is_secret BOOLEAN DEFAULT false,
  updated_by VARCHAR(255),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_configuration_key (key),
  INDEX idx_configuration_environment (environment)
);

-- Feature flags table
CREATE TABLE feature_flags (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(255) UNIQUE NOT NULL,
  description TEXT,
  enabled BOOLEAN NOT NULL DEFAULT false,
  enabled_for_users TEXT[], -- Array of user IDs (for gradual rollout)
  enabled_for_roles TEXT[], -- Array of role names
  environment VARCHAR(50) NOT NULL,
  rollout_percentage INT DEFAULT 100, -- 0-100 for gradual rollout
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  created_by VARCHAR(255),
  updated_by VARCHAR(255),
  INDEX idx_feature_flags_name (name),
  INDEX idx_feature_flags_environment (environment),
  INDEX idx_feature_flags_enabled (enabled)
);

-- Grid column configuration
CREATE TABLE grid_column_config (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  config_key VARCHAR(255) NOT NULL,
  column_id VARCHAR(255) NOT NULL,
  column_name VARCHAR(255) NOT NULL,
  data_type VARCHAR(50) NOT NULL,
  width INT,
  visible BOOLEAN DEFAULT true,
  filterable BOOLEAN DEFAULT true,
  sortable BOOLEAN DEFAULT true,
  groupable BOOLEAN DEFAULT false,
  frozen BOOLEAN DEFAULT false,
  format VARCHAR(50),
  format_options JSONB,
  sort_order INT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (config_key, column_id),
  INDEX idx_grid_column_config (config_key)
);

-- Grid behavior configuration
CREATE TABLE grid_behavior_config (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  config_key VARCHAR(255) UNIQUE NOT NULL,
  page_size INT DEFAULT 50,
  enable_virtualization BOOLEAN DEFAULT true,
  enable_selection BOOLEAN DEFAULT true,
  multi_select BOOLEAN DEFAULT true,
  enable_filtering BOOLEAN DEFAULT true,
  enable_sorting BOOLEAN DEFAULT true,
  enable_grouping BOOLEAN DEFAULT true,
  enable_export BOOLEAN DEFAULT true,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_grid_behavior_config_key (config_key)
);
```

### 3. Grid Data

```sql
-- Main grid data table (example for employee data)
CREATE TABLE grid_data (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  employee_id VARCHAR(50) UNIQUE NOT NULL,
  employee_name VARCHAR(255) NOT NULL,
  email VARCHAR(255) NOT NULL,
  department VARCHAR(100),
  job_title VARCHAR(100),
  salary DECIMAL(10, 2),
  hire_date DATE,
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  created_by UUID REFERENCES users(id),
  updated_by UUID REFERENCES users(id),
  INDEX idx_grid_data_employee_id (employee_id),
  INDEX idx_grid_data_department (department),
  INDEX idx_grid_data_is_active (is_active),
  FULLTEXT idx_grid_data_text (employee_name, email)
);

-- Grid metadata (for storing user preferences, filters, etc)
CREATE TABLE grid_metadata (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  config_key VARCHAR(255) NOT NULL,
  column_visibility JSONB, -- Store which columns are visible
  column_order JSONB, -- Store column order
  saved_filters JSONB, -- Store saved filter configurations
  saved_sorts JSONB, -- Store saved sort configurations
  grouping_config JSONB, -- Store grouping preferences
  frozen_column_count INT DEFAULT 1,
  page_size INT DEFAULT 50,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(user_id, config_key),
  INDEX idx_grid_metadata_user (user_id)
);

-- Grid export jobs
CREATE TABLE grid_exports (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id),
  config_key VARCHAR(255) NOT NULL,
  format VARCHAR(50) NOT NULL, -- excel, csv, pdf, xml
  status VARCHAR(50) NOT NULL DEFAULT 'PENDING', -- PENDING, PROCESSING, COMPLETED, FAILED
  progress INT DEFAULT 0,
  record_count INT,
  file_path VARCHAR(500),
  download_url VARCHAR(500),
  file_size BIGINT,
  error_message TEXT,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMP,
  expires_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP + INTERVAL '7 days',
  INDEX idx_grid_exports_user (user_id),
  INDEX idx_grid_exports_status (status),
  INDEX idx_grid_exports_expires_at (expires_at)
);
```

### 4. Notifications

```sql
-- Notifications table
CREATE TABLE notifications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  type VARCHAR(100) NOT NULL, -- export_completed, export_failed, grid_data_updated, etc
  title VARCHAR(255) NOT NULL,
  message TEXT,
  data JSONB, -- Additional context (export_id, etc)
  is_read BOOLEAN DEFAULT false,
  read_at TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expires_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP + INTERVAL '30 days',
  INDEX idx_notifications_user (user_id),
  INDEX idx_notifications_is_read (is_read),
  INDEX idx_notifications_created_at (created_at)
);
```

## Indexes Strategy

### Performance Indexes
- User lookups: `users(username)`, `users(email)`
- Session management: `sessions(user_id)`, `sessions(expires_at)`
- Audit trail: `audit_log(user_id)`, `audit_log(created_at)`
- Grid data: `grid_data(is_active)`, `grid_data(department)`
- Notifications: `notifications(user_id, is_read)`

### Analysis Indexes
```sql
-- For aggregations and reports
CREATE INDEX idx_grid_data_department_salary ON grid_data(department, salary);
CREATE INDEX idx_audit_log_action_created ON audit_log(action, created_at);
```

## Views for Common Queries

```sql
-- User with roles and permissions
CREATE VIEW user_with_roles AS
SELECT 
  u.id,
  u.username,
  u.email,
  ARRAY_AGG(DISTINCT r.name) as roles,
  ARRAY_AGG(DISTINCT p.name) as permissions
FROM users u
LEFT JOIN user_roles ur ON u.id = ur.user_id
LEFT JOIN roles r ON ur.role_id = r.id
LEFT JOIN role_permissions rp ON r.id = rp.role_id
LEFT JOIN permissions p ON rp.permission_id = p.id
WHERE u.is_active = true
GROUP BY u.id, u.username, u.email;

-- Active users count
CREATE VIEW active_users_count AS
SELECT COUNT(*) as count FROM users WHERE is_active = true;

-- Export statistics
CREATE VIEW export_statistics AS
SELECT 
  DATE(created_at) as export_date,
  format,
  COUNT(*) as count,
  SUM(record_count) as total_records
FROM grid_exports
WHERE status = 'COMPLETED'
GROUP BY DATE(created_at), format;
```

## Migration Strategy

Using Liquibase/Flyway:

```sql
-- db/changelog/001-initial-schema.sql
-- Includes all tables, indexes, views

-- db/changelog/002-add-feature-flags.sql
-- Adds feature flags table and configuration

-- db/changelog/003-add-grid-export.sql
-- Adds export job tracking
```

## Data Retention Policy

```sql
-- Delete expired sessions (weekly)
DELETE FROM sessions WHERE expires_at < NOW();

-- Delete expired refresh tokens (weekly)
DELETE FROM refresh_tokens WHERE expires_at < NOW();

-- Delete expired exports (weekly)
DELETE FROM grid_exports WHERE expires_at < NOW();

-- Archive old audit logs (monthly)
INSERT INTO audit_log_archive
SELECT * FROM audit_log WHERE created_at < NOW() - INTERVAL '90 days';
DELETE FROM audit_log WHERE created_at < NOW() - INTERVAL '90 days';
```

## Backup Strategy

```bash
# Daily backups
pg_dump -U postgres enterprise_grid > backup_$(date +%Y%m%d).sql

# Point-in-time recovery (WAL archiving enabled in postgresql.conf)
archive_mode = on
archive_command = 'cp %p /backup/wal_archive/%f'
```

## Connection Pool Configuration

```yaml
# Java (HikariCP)
spring:
  datasource:
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000
      idle-timeout: 600000
      max-lifetime: 1800000

# Python (SQLAlchemy)
database:
  pool_size: 20
  max_overflow: 40
  pool_pre_ping: true
  pool_recycle: 3600
```

## Performance Optimization

1. **Pagination** - Always paginate large result sets
2. **Indexes** - Index frequently filtered/sorted columns
3. **Partitioning** - Partition large tables by date or status
4. **Caching** - Cache configuration and feature flags (TTL: 5 minutes)
5. **Connection pooling** - Reuse connections
6. **Statistics** - Run `ANALYZE` regularly for query optimization

## Disaster Recovery

1. **Backup frequency**: Daily full backup + hourly incremental
2. **Retention**: 30 days backup retention
3. **Testing**: Monthly restoration test
4. **Documentation**: Runbook for RTO/RPO procedures
5. **Monitoring**: Alert on backup failures

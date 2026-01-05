# 🏗️ Micro Frontend (MFE) Architecture - Host Controls Auth

## Overview

This is a **Host-Controlled Micro Frontend Architecture** where:

- **Host (Shell)** - Controls all authentication and authorization
- **Remote Modules** - Consume auth from host, focus on business logic
- **Module Federation** - Webpack 5 / Vite Module Federation for module loading
- **Shared State** - Auth state shared globally via Context API

## MFE Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                    Browser / Web Client                        │
└────────────────────────────────────────────────────────────────┘
                            ↓
┌────────────────────────────────────────────────────────────────┐
│                     SHELL (Host App)                            │
│  - Entry Point                                                 │
│  - Navigation/Routing                                          │
│  - Global State Management                                     │
│  - Configuration Loading                                       │
│  - Module Registry                                             │
│  - Layout & Theme                                              │
└────────────────────────────────────────────────────────────────┘
        ↓                   ↓                   ↓           ↓
    ┌────────────┐  ┌──────────────┐  ┌────────────┐  ┌─────────┐
    │  Grid Mod  │  │  Auth Mod    │  │  Forms Mod │  │  UI Lib │
    │  (Remote)  │  │  (Remote)    │  │  (Remote)  │  │(Shared) │
    └────────────┘  └──────────────┘  └────────────┘  └─────────┘
```

## Modules Breakdown

### 1. Shell (Host Application)

**Purpose**: Entry point, navigation, global state management

**Technologies**: React 18, React Router v6, Zustand, TypeScript

**Responsibilities**:
- Application bootstrap and initialization
- Top-level routing and navigation
- Module loading and registration
- Global context and state
- Layout shell (header, sidebar, footer)
- Theme management
- Configuration loading
- Error boundaries

**Package Configuration** (`frontend/packages/shell/package.json`):
```json
{
  "name": "@enterprise/shell",
  "version": "1.0.0",
  "main": "./src/index",
  "types": "./src/index.ts",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.0.0",
    "react-dom": "^18.0.0",
    "react-router-dom": "^6.0.0",
    "zustand": "^4.0.0",
    "@mui/material": "^5.0.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.0.0",
    "vite": "^4.0.0"
  }
}
```

### 2. Grid Component (Remote Module)

**Purpose**: Advanced data grid with all features

**Technologies**: React, AG-Grid/TanStack Table, TypeScript

**Features**:
- Dynamic column visibility (checkbox-based)
- Column-level filtering
- Row/column grouping
- Frozen rows and columns
- Group headers with filters
- Pagination and virtualization
- Configuration-driven column definitions
- Export functionality integration

**Webpack Configuration for Module Federation**:
```javascript
module.exports = {
  plugins: [
    new ModuleFederationPlugin({
      name: 'gridComponent',
      filename: 'remoteEntry.js',
      exposes: {
        './Grid': './src/components/Grid',
        './hooks': './src/hooks',
        './types': './src/types'
      },
      shared: ['react', 'react-dom']
    })
  ]
};
```

**Export API**:
```typescript
// src/index.ts
export { Grid, GridProps } from './components/Grid';
export { useGridData } from './hooks/useGridData';
export { useGridConfig } from './hooks/useGridConfig';
export type { GridColumn, GridRow, FilterConfig } from './types';
```

### 3. Auth Module (Remote Module)

**Purpose**: Authentication UI and flows

**Technologies**: React, React Hook Form, TypeScript

**Screens**:
- Login form (username/email + password)
- Register form
- Forgot password flow
- Password reset
- Profile management
- Permission viewer

**Webpack Configuration**:
```javascript
module.exports = {
  plugins: [
    new ModuleFederationPlugin({
      name: 'authModule',
      filename: 'remoteEntry.js',
      exposes: {
        './LoginForm': './src/pages/LoginForm',
        './ProfilePage': './src/pages/ProfilePage',
        './ProtectedRoute': './src/components/ProtectedRoute',
        './useAuth': './src/hooks/useAuth'
      },
      shared: ['react', 'react-dom', 'zustand']
    })
  ]
};
```

### 4. Forms Module (Remote Module)

**Purpose**: Reusable form components with validation

**Technologies**: React, React Hook Form, Zod/Yup, TypeScript

**Components**:
- Input text fields
- Radio buttons
- Checkboxes
- Text areas
- Select dropdowns
- Date pickers
- File uploads
- Form validation wrapper
- Error display
- Success messages

**Webpack Configuration**:
```javascript
module.exports = {
  plugins: [
    new ModuleFederationPlugin({
      name: 'formsModule',
      filename: 'remoteEntry.js',
      exposes: {
        './FormBuilder': './src/components/FormBuilder',
        './Input': './src/components/Input',
        './Select': './src/components/Select',
        './Checkbox': './src/components/Checkbox',
        './useForm': './src/hooks/useForm'
      },
      shared: ['react', 'react-dom', 'react-hook-form']
    })
  ]
};
```

### 5. UI Components Library (Shared Module)

**Purpose**: Design system and reusable UI components

**Technologies**: React, Material-UI, Tailwind CSS, TypeScript

**Components**:
- Button (primary, secondary, danger)
- Card
- Modal/Dialog
- Toast/Snackbar
- Loading spinner
- Skeleton loader
- Breadcrumb
- Pagination
- Tabs
- Dropdown menu
- Icon wrapper
- Badge
- Alert

**Module Federation Configuration** (Shared, not remote):
```javascript
module.exports = {
  plugins: [
    new ModuleFederationPlugin({
      name: 'uiComponents',
      filename: 'remoteEntry.js',
      exposes: {
        './Button': './src/components/Button',
        './Modal': './src/components/Modal',
        './Toast': './src/components/Toast',
        './icons': './src/icons'
      },
      shared: [
        {
          react: { singleton: true, requiredVersion: '^18.0.0' },
          'react-dom': { singleton: true, requiredVersion: '^18.0.0' }
        }
      ]
    })
  ]
};
```

## Communication Between Modules

### 1. Event System (Custom Events)

Modules communicate via custom events for loose coupling:

```typescript
// Broadcasting an event from Grid Module
const event = new CustomEvent('grid:export', {
  detail: { format: 'excel', data: gridData }
});
window.dispatchEvent(event);

// Listening from Shell
window.addEventListener('grid:export', (event) => {
  const { format, data } = event.detail;
  // Handle export
});
```

### 2. Shared Store (Zustand)

Global state for cross-module data:

```typescript
// store/appStore.ts
import { create } from 'zustand';

export const useAppStore = create((set) => ({
  user: null,
  setUser: (user) => set({ user }),
  
  selectedRows: [],
  setSelectedRows: (rows) => set({ selectedRows: rows }),
  
  notifications: [],
  addNotification: (notification) => set(state => ({
    notifications: [...state.notifications, notification]
  }))
}));

// In Grid Module
import { useAppStore } from '@enterprise/shell/store';

function Grid() {
  const selectedRows = useAppStore(state => state.selectedRows);
  // Use selected rows
}
```

### 3. Shared Services

API services and utilities shared across modules:

```typescript
// services/api.ts
export const gridApi = {
  fetchData: async (config) => { /* ... */ },
  exportData: async (data, format) => { /* ... */ }
};

export const authApi = {
  login: async (credentials) => { /* ... */ },
  logout: async () => { /* ... */ }
};

// In any module
import { gridApi } from '@enterprise/shell/services/api';
```

## Module Loading Strategy

### Runtime Module Federation

```typescript
// shell/src/utils/moduleLoader.ts
export async function loadModule(moduleName: string, scope: string, module: string) {
  await __webpack_init_sharing__('default');
  const container = window[scope];
  await container.init(__webpack_share_scopes__.default);
  
  const factory = await window[scope].get(module);
  return factory();
}

// Usage
const GridComponent = await loadModule('gridComponent', 'gridComponent', './Grid');
const { LoginForm } = await loadModule('authModule', 'authModule', './LoginForm');
```

### Module Registry

```typescript
// shell/src/config/modules.ts
export const moduleRegistry = {
  grid: {
    scope: 'gridComponent',
    module: './Grid',
    url: 'http://localhost:3001/remoteEntry.js'
  },
  auth: {
    scope: 'authModule',
    module: './LoginForm',
    url: 'http://localhost:3002/remoteEntry.js'
  },
  forms: {
    scope: 'formsModule',
    module: './FormBuilder',
    url: 'http://localhost:3003/remoteEntry.js'
  }
};

// Dynamic loading
async function mountModule(moduleKey: string) {
  const moduleConfig = moduleRegistry[moduleKey];
  // Load script tag
  // Initialize module
  // Return component
}
```

## Shared Dependencies

Singleton pattern prevents duplicate libraries:

```javascript
// webpack.config.js
new ModuleFederationPlugin({
  shared: {
    react: {
      singleton: true,
      requiredVersion: '^18.0.0',
      strictVersion: false
    },
    'react-dom': {
      singleton: true,
      requiredVersion: '^18.0.0',
      strictVersion: false
    },
    zustand: {
      singleton: true,
      requiredVersion: '^4.0.0'
    }
  }
})
```

## Development Workflow

### Local Development

All modules run independently:

```bash
# Terminal 1 - Shell
cd frontend/packages/shell
npm run dev  # http://localhost:3000

# Terminal 2 - Grid Module
cd frontend/packages/grid-component
npm run dev  # http://localhost:3001

# Terminal 3 - Auth Module
cd frontend/packages/auth-module
npm run dev  # http://localhost:3002

# Terminal 4 - Forms Module
cd frontend/packages/forms-module
npm run dev  # http://localhost:3003
```

### Module Configuration in Shell

```typescript
// shell/.env.development
VITE_GRID_URL=http://localhost:3001/remoteEntry.js
VITE_AUTH_URL=http://localhost:3002/remoteEntry.js
VITE_FORMS_URL=http://localhost:3003/remoteEntry.js

// shell/.env.production
VITE_GRID_URL=https://cdn.example.com/grid/remoteEntry.js
VITE_AUTH_URL=https://cdn.example.com/auth/remoteEntry.js
VITE_FORMS_URL=https://cdn.example.com/forms/remoteEntry.js
```

## Deployment Strategy

### Independent Deployments

Each module can be deployed independently:

```bash
# Deploy Grid Module
cd frontend/packages/grid-component
npm run build
# Output: dist/remoteEntry.js, dist/main-*.js

# Upload to S3/CDN
aws s3 sync dist/ s3://my-cdn/grid/v2.1/
```

### Blue-Green Deployment

```bash
# Deploy to staging first
aws s3 sync dist/ s3://my-cdn/grid/staging/

# Test thoroughly

# Deploy to production (versioned)
aws s3 sync dist/ s3://my-cdn/grid/v2.1/

# Update module registry in shell
# Trigger shell redeploy
```

### Module Versioning

```javascript
// package.json
{
  "name": "@enterprise/grid-component",
  "version": "2.1.0"  // Semantic versioning
}

// Module registry
{
  grid: {
    url: 'https://cdn.example.com/grid/v2.1/remoteEntry.js'
  }
}
```

## Error Handling & Fallbacks

### Module Load Failures

```typescript
async function loadModuleWithFallback(moduleName: string) {
  try {
    const module = await loadModule(moduleName);
    return module;
  } catch (error) {
    console.error(`Failed to load ${moduleName}`, error);
    // Show error UI
    // Provide fallback or disable feature
    return null;
  }
}
```

### Error Boundary Component

```typescript
class ModuleErrorBoundary extends React.Component {
  render() {
    if (this.state.hasError) {
      return (
        <Alert severity="error">
          Failed to load module. Please refresh the page.
        </Alert>
      );
    }
    return this.props.children;
  }
}
```

## Performance Optimization

### Code Splitting

Each module is independently bundled and code-split:

```javascript
// webpack.config.js
optimization: {
  splitChunks: {
    chunks: 'all',
    cacheGroups: {
      vendor: {
        test: /[\\/]node_modules[\\/]/,
        name: 'vendors',
        priority: 10
      }
    }
  }
}
```

### Lazy Loading

Load modules on-demand:

```typescript
const GridModule = lazy(() => loadModule('gridComponent'));

<Suspense fallback={<LoadingSpinner />}>
  <GridModule />
</Suspense>
```

### Bundle Analysis

Monitor bundle sizes:

```bash
npm install --save-dev webpack-bundle-analyzer
npm run analyze
```

## Versioning & Compatibility

### Semantic Versioning

```
MAJOR.MINOR.PATCH
  2  .  1  .  0

- MAJOR: Breaking changes
- MINOR: New features (backward compatible)
- PATCH: Bug fixes
```

### Compatibility Matrix

```
Shell v2.0.0 requires:
  - Grid Component: ^2.0.0
  - Auth Module: ^1.5.0
  - Forms Module: ^1.3.0
```

## Development Best Practices

1. **Keep modules independent** - Minimal coupling between modules
2. **Use shared store** - Avoid prop drilling, use Zustand
3. **Document APIs** - Clear interfaces for each module export
4. **Version dependencies** - Control versions in shared
5. **Test in isolation** - Test modules independently first
6. **Monitor performance** - Track module load times
7. **Error handling** - Graceful failures and fallbacks
8. **Consistent styling** - Use shared UI components library
9. **Type safety** - Export types from each module
10. **CI/CD integration** - Automated testing and deployment

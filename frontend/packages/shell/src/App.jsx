import React, { Suspense, lazy } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { ProtectedRoute, PublicRoute } from './components/ProtectedRoute';
import { LoginPage } from './pages/LoginPage';
import { DashboardLayout } from './layouts/DashboardLayout';
import { CircularProgress, Box } from '@mui/material';

// Lazy load remote modules
const GridComponent = lazy(() => import('gridComponent/Grid').catch(() => ({ default: () => <div>Grid Module Failed</div> })));
const FormsModule = lazy(() => import('formsModule/Forms').catch(() => ({ default: () => <div>Forms Module Failed</div> })));
const AuthModule = lazy(() => import('authModule/Auth').catch(() => ({ default: () => <div>Auth Module Failed</div> })));

// Loading fallback
const LoadingFallback = () => (
  <Box display="flex" justifyContent="center" alignItems="center" minHeight="80vh">
    <CircularProgress />
  </Box>
);

// Unauthorized page
const UnauthorizedPage = () => (
  <Box sx={{ p: 3, textAlign: 'center' }}>
    <h1>Access Denied</h1>
    <p>You don't have permission to access this resource.</p>
  </Box>
);

const App = () => {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public Routes */}
          <Route
            path="/login"
            element={
              <PublicRoute>
                <LoginPage />
              </PublicRoute>
            }
          />

          {/* Protected Routes */}
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <DashboardLayout>
                  <Suspense fallback={<LoadingFallback />}>
                    <GridComponent />
                  </Suspense>
                </DashboardLayout>
              </ProtectedRoute>
            }
          />

          <Route
            path="/forms"
            element={
              <ProtectedRoute requiredPermission="create">
                <DashboardLayout>
                  <Suspense fallback={<LoadingFallback />}>
                    <FormsModule />
                  </Suspense>
                </DashboardLayout>
              </ProtectedRoute>
            }
          />

          <Route
            path="/settings"
            element={
              <ProtectedRoute requiredRoles={['admin']}>
                <DashboardLayout>
                  <Suspense fallback={<LoadingFallback />}>
                    <AuthModule />
                  </Suspense>
                </DashboardLayout>
              </ProtectedRoute>
            }
          />

          {/* Error Routes */}
          <Route path="/unauthorized" element={<UnauthorizedPage />} />

          {/* Default Redirect */}
          <Route path="/" element={<PublicRoute><LoginPage /></PublicRoute>} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
};

export default App;

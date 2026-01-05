import React from 'react';
import { useAuthStore } from '../stores/authStore';
import { authService } from '../services/authService';

export const AuthContext = React.createContext(undefined);

/**
 * Host Application Auth Provider
 * - Manages authentication state globally
 * - Provides auth context to all modules
 * - Controls token lifecycle
 */
export const AuthProvider = ({ children }) => {
  const store = useAuthStore();

  // Check authentication on mount
  React.useEffect(() => {
    store.checkAuth();
  }, []);

  const value = {
    isAuthenticated: store.isAuthenticated,
    isLoading: store.isLoading,
    user: store.user,
    error: store.error,
    login: store.login,
    logout: store.logout,
    hasPermission: store.hasPermission,
    hasRole: store.hasRole,
    getTokensForModule: () => authService.getTokensForModule(),
    getAxiosInstance: () => authService.getAxiosInstance(),
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

/**
 * Hook to use auth context
 */
export const useAuth = () => {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

export default AuthProvider;

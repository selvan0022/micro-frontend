import React, { ReactNode, useEffect } from 'react';
import { useAuthStore } from '../stores/authStore';
import { authService, User } from '../services/authService';

export interface AuthContextType {
  isAuthenticated: boolean;
  isLoading: boolean;
  user: User | null;
  error: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  hasPermission: (permission: string) => boolean;
  hasRole: (role: string | string[]) => boolean;
  getTokensForModule: () => { accessToken: string; user: User } | null;
  getAxiosInstance: () => any;
}

export const AuthContext = React.createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

/**
 * Host Application Auth Provider
 * - Manages authentication state globally
 * - Provides auth context to all modules
 * - Controls token lifecycle
 */
export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const store = useAuthStore();

  // Check authentication on mount
  useEffect(() => {
    store.checkAuth();
  }, []);

  const value: AuthContextType = {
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
export const useAuth = (): AuthContextType => {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};

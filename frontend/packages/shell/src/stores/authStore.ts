import { create } from 'zustand';
import { authService, User, AuthTokens } from '../services/authService';

export interface AuthState {
  // State
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  user: User | null;

  // Actions
  login: (username: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  checkAuth: () => Promise<void>;
  clearError: () => void;

  // Selectors
  hasPermission: (permission: string) => boolean;
  hasRole: (role: string | string[]) => boolean;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  // Initial state
  isAuthenticated: authService.isAuthenticated(),
  isLoading: false,
  error: null,
  user: authService.getUser(),

  // Actions
  login: async (username: string, password: string) => {
    set({ isLoading: true, error: null });
    try {
      const user = await authService.login(username, password);
      set({
        isAuthenticated: true,
        user,
        isLoading: false,
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Login failed';
      set({
        isAuthenticated: false,
        error: message,
        isLoading: false,
      });
      throw error;
    }
  },

  logout: async () => {
    set({ isLoading: true });
    try {
      await authService.logout();
      set({
        isAuthenticated: false,
        user: null,
        error: null,
        isLoading: false,
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Logout failed';
      set({
        error: message,
        isLoading: false,
      });
      throw error;
    }
  },

  checkAuth: async () => {
    if (!authService.isAuthenticated()) {
      set({ isAuthenticated: false, user: null });
      return;
    }

    set({ isLoading: true });
    try {
      const user = await authService.getCurrentUser();
      set({
        isAuthenticated: true,
        user,
        isLoading: false,
      });
    } catch (error) {
      set({
        isAuthenticated: false,
        user: null,
        isLoading: false,
      });
    }
  },

  clearError: () => set({ error: null }),

  // Selectors
  hasPermission: (permission: string) => {
    const { user } = get();
    return user?.permissions.includes(permission) ?? false;
  },

  hasRole: (role: string | string[]) => {
    const { user } = get();
    if (!user) return false;

    if (typeof role === 'string') {
      return user.roles.includes(role);
    }

    return role.some((r) => user.roles.includes(r));
  },
}));

import { jwtDecode } from 'jwt-decode';
import axios from 'axios';

export class HostAuthService {
  static instance = null;
  axiosInstance = null;
  accessToken = null;
  refreshToken = null;
  user = null;
  apiUrl = null;

  constructor(apiUrl = 'http://localhost:8000/api') {
    this.apiUrl = apiUrl;
    this.axiosInstance = axios.create({
      baseURL: apiUrl,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor for auth token
    this.axiosInstance.interceptors.request.use((config) => {
      if (this.accessToken) {
        config.headers.Authorization = `Bearer ${this.accessToken}`;
      }
      return config;
    });

    // Response interceptor for token refresh
    this.axiosInstance.interceptors.response.use(
      (response) => response,
      async (error) => {
        const originalRequest = error.config;

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const newTokens = await this.refreshAccessToken();
            this.accessToken = newTokens.access_token;
            this.refreshToken = newTokens.refresh_token;
            localStorage.setItem('auth_tokens', JSON.stringify(newTokens));

            originalRequest.headers.Authorization = `Bearer ${this.accessToken}`;
            return this.axiosInstance(originalRequest);
          } catch (refreshError) {
            this.logout();
            throw refreshError;
          }
        }

        return Promise.reject(error);
      }
    );

    this.loadPersistedTokens();
  }

  static getInstance(apiUrl) {
    if (!HostAuthService.instance) {
      HostAuthService.instance = new HostAuthService(apiUrl);
    }
    return HostAuthService.instance;
  }

  /**
   * Login with username and password
   */
  async login(username, password) {
    try {
      const response = await this.axiosInstance.post('/auth/login', {
        username,
        password,
      });

      const { access_token, refresh_token } = response.data;

      this.accessToken = access_token;
      this.refreshToken = refresh_token;

      const decoded = jwtDecode(access_token);
      this.user = {
        id: decoded.sub,
        username: decoded.username,
        email: decoded.email,
        full_name: decoded.full_name,
        roles: decoded.roles,
        permissions: decoded.permissions,
      };

      localStorage.setItem('auth_tokens', JSON.stringify({
        access_token,
        refresh_token,
        token_type: 'Bearer',
      }));

      return this.user;
    } catch (error) {
      throw new Error('Login failed: ' + error.message);
    }
  }

  /**
   * Refresh access token using refresh token
   */
  async refreshAccessToken() {
    if (!this.refreshToken) {
      throw new Error('No refresh token available');
    }

    const response = await this.axiosInstance.post('/auth/refresh', {
      refresh_token: this.refreshToken,
    });

    return response.data;
  }

  /**
   * Logout user
   */
  async logout() {
    try {
      if (this.refreshToken) {
        await this.axiosInstance.post('/auth/logout', {
          refresh_token: this.refreshToken,
        });
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      this.accessToken = null;
      this.refreshToken = null;
      this.user = null;
      localStorage.removeItem('auth_tokens');
    }
  }

  /**
   * Get current user
   */
  async getCurrentUser() {
    if (this.user) {
      return this.user;
    }

    try {
      const response = await this.axiosInstance.get('/auth/me');
      this.user = response.data;
      return this.user;
    } catch (error) {
      this.logout();
      throw error;
    }
  }

  /**
   * Load persisted tokens from storage
   */
  loadPersistedTokens() {
    const stored = localStorage.getItem('auth_tokens');
    if (stored) {
      try {
        const tokens = JSON.parse(stored);
        this.accessToken = tokens.access_token;
        this.refreshToken = tokens.refresh_token;

        if (this.accessToken) {
          const decoded = jwtDecode(this.accessToken);
          this.user = {
            id: decoded.sub,
            username: decoded.username,
            email: decoded.email,
            full_name: decoded.full_name,
            roles: decoded.roles,
            permissions: decoded.permissions,
          };
        }
      } catch (error) {
        console.error('Failed to load persisted tokens:', error);
        localStorage.removeItem('auth_tokens');
      }
    }
  }

  /**
   * Check if user is authenticated
   */
  isAuthenticated() {
    if (!this.accessToken) return false;

    try {
      const decoded = jwtDecode(this.accessToken);
      return decoded.exp * 1000 > Date.now();
    } catch {
      return false;
    }
  }

  /**
   * Get access token
   */
  getAccessToken() {
    return this.accessToken;
  }

  /**
   * Get current user
   */
  getUser() {
    return this.user;
  }

  /**
   * Check if user has permission
   */
  hasPermission(permission) {
    return this.user?.permissions.includes(permission) ?? false;
  }

  /**
   * Check if user has any of the roles
   */
  hasRole(roles) {
    return this.user?.roles.some((role) => roles.includes(role)) ?? false;
  }

  /**
   * Check if user has all of the roles
   */
  hasAllRoles(roles) {
    return roles.every((role) => this.user?.roles.includes(role)) ?? false;
  }

  /**
   * Share tokens with micro-frontend modules
   */
  getTokensForModule() {
    if (!this.accessToken || !this.user) {
      return null;
    }
    return {
      accessToken: this.accessToken,
      user: this.user,
    };
  }

  /**
   * Get axios instance for modules
   */
  getAxiosInstance() {
    return this.axiosInstance;
  }
}

export const authService = HostAuthService.getInstance();

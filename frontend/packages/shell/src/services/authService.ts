import { jwtDecode } from 'jwt-decode';
import axios, { AxiosInstance } from 'axios';

export interface User {
  id: string;
  username: string;
  email: string;
  full_name: string;
  roles: string[];
  permissions: string[];
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface DecodedToken {
  sub: string;
  username: string;
  email: string;
  full_name: string;
  roles: string[];
  permissions: string[];
  iat: number;
  exp: number;
}

export class HostAuthService {
  private static instance: HostAuthService;
  private axiosInstance: AxiosInstance;
  private accessToken: string | null = null;
  private refreshToken: string | null = null;
  private user: User | null = null;
  private apiUrl: string;

  private constructor(apiUrl: string = 'http://localhost:8000/api') {
    this.apiUrl = apiUrl;
    this.axiosInstance = axios.create({
      baseURL: apiUrl,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add request interceptor for auth token
    this.axiosInstance.interceptors.request.use((config) => {
      if (this.accessToken) {
        config.headers.Authorization = `Bearer ${this.accessToken}`;
      }
      return config;
    });

    // Add response interceptor for token refresh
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

    // Load persisted tokens
    this.loadPersistedTokens();
  }

  static getInstance(apiUrl?: string): HostAuthService {
    if (!HostAuthService.instance) {
      HostAuthService.instance = new HostAuthService(apiUrl);
    }
    return HostAuthService.instance;
  }

  /**
   * Login with username and password
   */
  async login(username: string, password: string): Promise<User> {
    try {
      const response = await this.axiosInstance.post<AuthTokens>('/auth/login', {
        username,
        password,
      });

      const { access_token, refresh_token } = response.data;

      // Decode and store tokens
      this.accessToken = access_token;
      this.refreshToken = refresh_token;

      // Decode token to get user info
      const decoded = jwtDecode<DecodedToken>(access_token);
      this.user = {
        id: decoded.sub,
        username: decoded.username,
        email: decoded.email,
        full_name: decoded.full_name,
        roles: decoded.roles,
        permissions: decoded.permissions,
      };

      // Persist tokens
      localStorage.setItem('auth_tokens', JSON.stringify({
        access_token,
        refresh_token,
        token_type: 'Bearer',
      }));

      return this.user;
    } catch (error) {
      throw new Error('Login failed: ' + (error as Error).message);
    }
  }

  /**
   * Refresh access token using refresh token
   */
  private async refreshAccessToken(): Promise<AuthTokens> {
    if (!this.refreshToken) {
      throw new Error('No refresh token available');
    }

    const response = await this.axiosInstance.post<AuthTokens>('/auth/refresh', {
      refresh_token: this.refreshToken,
    });

    return response.data;
  }

  /**
   * Logout user
   */
  async logout(): Promise<void> {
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
  async getCurrentUser(): Promise<User> {
    if (this.user) {
      return this.user;
    }

    try {
      const response = await this.axiosInstance.get<User>('/auth/me');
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
  private loadPersistedTokens(): void {
    const stored = localStorage.getItem('auth_tokens');
    if (stored) {
      try {
        const tokens = JSON.parse(stored) as AuthTokens;
        this.accessToken = tokens.access_token;
        this.refreshToken = tokens.refresh_token;

        // Decode to get user info
        if (this.accessToken) {
          const decoded = jwtDecode<DecodedToken>(this.accessToken);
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
  isAuthenticated(): boolean {
    if (!this.accessToken) return false;

    try {
      const decoded = jwtDecode<DecodedToken>(this.accessToken);
      return decoded.exp * 1000 > Date.now();
    } catch {
      return false;
    }
  }

  /**
   * Get access token
   */
  getAccessToken(): string | null {
    return this.accessToken;
  }

  /**
   * Get current user
   */
  getUser(): User | null {
    return this.user;
  }

  /**
   * Check if user has permission
   */
  hasPermission(permission: string): boolean {
    return this.user?.permissions.includes(permission) ?? false;
  }

  /**
   * Check if user has any of the roles
   */
  hasRole(roles: string[]): boolean {
    return this.user?.roles.some((role) => roles.includes(role)) ?? false;
  }

  /**
   * Check if user has all of the roles
   */
  hasAllRoles(roles: string[]): boolean {
    return roles.every((role) => this.user?.roles.includes(role)) ?? false;
  }

  /**
   * Share tokens with micro-frontend modules
   */
  getTokensForModule(): { accessToken: string; user: User } | null {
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
  getAxiosInstance(): AxiosInstance {
    return this.axiosInstance;
  }
}

export const authService = HostAuthService.getInstance();

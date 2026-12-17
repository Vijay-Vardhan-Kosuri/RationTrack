import { create } from "zustand";
import { apiClient } from "../api/client";
import type { RoleCode, User } from "../types";

interface AuthState {
  user: User | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  setSession: (access: string, refresh: string, user: User) => void;
  refreshProfile: () => Promise<void>;
  logout: () => Promise<void>;
  hasRole: (...roles: RoleCode[]) => boolean;
  hasPermission: (perm: string) => boolean;
}

function loadStoredUser(): User | null {
  try {
    const raw = localStorage.getItem("rt_user");
    return raw ? (JSON.parse(raw) as User) : null;
  } catch {
    return null;
  }
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: loadStoredUser(),
  accessToken: localStorage.getItem("rt_access_token"),
  isAuthenticated: Boolean(localStorage.getItem("rt_access_token") && loadStoredUser()),

  setSession: (access, refresh, user) => {
    localStorage.setItem("rt_access_token", access);
    localStorage.setItem("rt_refresh_token", refresh);
    localStorage.setItem("rt_user", JSON.stringify(user));
    set({ accessToken: access, user, isAuthenticated: true });
  },

  refreshProfile: async () => {
    const res = await apiClient.get<User>("/accounts/users/me/");
    localStorage.setItem("rt_user", JSON.stringify(res.data));
    set({ user: res.data, isAuthenticated: true });
  },

  logout: async () => {
    const refresh = localStorage.getItem("rt_refresh_token");
    try {
      await apiClient.post("/auth/logout/", { refresh });
    } catch {
      // Ignore network errors during logout
    } finally {
      localStorage.removeItem("rt_access_token");
      localStorage.removeItem("rt_refresh_token");
      localStorage.removeItem("rt_user");
      set({ accessToken: null, user: null, isAuthenticated: false });
    }
  },

  hasRole: (...roles) => {
    const u = get().user;
    if (!u) return false;
    if (u.role_code === "SUPER_ADMIN") return true;
    return roles.includes(u.role_code);
  },

  hasPermission: (perm) => {
    const u = get().user;
    if (!u) return false;
    if (u.role_code === "SUPER_ADMIN" || u.permissions?.includes("*")) return true;
    return Boolean(u.permissions?.includes(perm));
  },
}));

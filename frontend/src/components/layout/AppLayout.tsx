import { useState } from "react";
import { Link, Outlet, useLocation, useNavigate } from "react-router-dom";
import {
  ArrowLeftRight,
  BarChart3,
  Bell,
  CalendarCheck,
  ChevronRight,
  ClipboardCheck,
  CreditCard,
  FileClock,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquareWarning,
  Package,
  Receipt,
  Settings,
  Shield,
  ShieldCheck,
  ShoppingBag,
  Store,
  UserCog,
  Users,
  Warehouse,
  X,
} from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import { NAV_ITEMS } from "../../constants/navigation";
import { useAuthStore } from "../../store/authStore";
import type { PaginatedResponse } from "../../types";

const ICON_MAP: Record<string, React.ComponentType<{ className?: string }>> = {
  LayoutDashboard,
  Users,
  CreditCard,
  Package,
  Warehouse,
  Store,
  ArrowLeftRight,
  CalendarCheck,
  ShoppingBag,
  Receipt,
  MessageSquareWarning,
  ClipboardCheck,
  BarChart3,
  Bell,
  UserCog,
  ShieldCheck,
  FileClock,
  Settings,
};

export function AppLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { user, logout, hasRole } = useAuthStore();
  const location = useLocation();
  const navigate = useNavigate();

  const { data: unreadNotifs } = useQuery({
    queryKey: ["unread-notifications-count"],
    queryFn: async () => {
      const res = await apiClient.get<PaginatedResponse<{ id: number }>>("/notifications/items/?is_read=false");
      return res.data.count;
    },
    refetchInterval: 30000,
    enabled: Boolean(user),
  });

  const visibleNav = NAV_ITEMS.filter((item) => !item.roles || hasRole(...item.roles));
  const currentNav = visibleNav.find((n) => location.pathname.startsWith(n.path));

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex bg-slate-50">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-slate-900/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-64 bg-gov-navy text-slate-100 flex flex-col transition-transform lg:static lg:translate-x-0 no-print ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between px-4 h-14 border-b border-slate-700/70">
          <Link to="/dashboard" className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded bg-teal-600 flex items-center justify-center">
              <Shield className="w-4 h-4 text-white" />
            </div>
            <div>
              <div className="text-sm font-bold tracking-tight text-white">RationTrack</div>
              <div className="text-[10px] uppercase tracking-wider text-slate-300">PDS Portal</div>
            </div>
          </Link>
          <button
            type="button"
            className="lg:hidden p-1 text-slate-300 hover:text-white"
            onClick={() => setSidebarOpen(false)}
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto py-3 px-2.5 space-y-0.5" aria-label="Main Navigation">
          {visibleNav.map((item) => {
            const Icon = ICON_MAP[item.icon] || LayoutDashboard;
            const active = location.pathname === item.path || location.pathname.startsWith(`${item.path}/`);
            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setSidebarOpen(false)}
                className={`flex items-center justify-between px-3 py-2 rounded text-sm transition-colors ${
                  active
                    ? "bg-teal-700 text-white font-medium"
                    : "text-slate-300 hover:bg-slate-800 hover:text-white"
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <Icon className="w-4 h-4 shrink-0" />
                  <span>{item.label}</span>
                </span>
                {item.path === "/notifications" && typeof unreadNotifs === "number" && unreadNotifs > 0 && (
                  <span className="px-1.5 py-0.5 text-[10px] font-semibold bg-amber-500 text-slate-950 rounded-full">
                    {unreadNotifs}
                  </span>
                )}
              </Link>
            );
          })}
        </nav>

        <div className="p-3 border-t border-slate-700/70 text-xs text-slate-300">
          <div className="font-medium text-white truncate">{user?.full_name}</div>
          <div className="text-[11px] text-teal-300 mt-0.5">{user?.role_code.replace(/_/g, " ")}</div>
          {user?.district_name && (
            <div className="text-[11px] text-slate-400 mt-0.5">District: {user.district_name}</div>
          )}
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-14 bg-white border-b border-slate-200 px-4 lg:px-6 flex items-center justify-between no-print">
          <div className="flex items-center gap-3">
            <button
              type="button"
              aria-label="Open menu"
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-1.5 rounded border border-slate-200 text-slate-600"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-1.5 text-sm text-slate-500">
              <span>RationTrack</span>
              <ChevronRight className="w-3.5 h-3.5" />
              <span className="font-medium text-slate-900">{currentNav?.label || "Workspace"}</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Link
              to="/notifications"
              className="relative p-2 text-slate-600 hover:text-slate-900 rounded hover:bg-slate-100"
              aria-label="Notifications"
            >
              <Bell className="w-4 h-4" />
              {typeof unreadNotifs === "number" && unreadNotifs > 0 && (
                <span className="absolute top-1 right-1 w-2 h-2 bg-rose-600 rounded-full" />
              )}
            </Link>
            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-700 border border-slate-300 rounded hover:bg-slate-100"
            >
              <LogOut className="w-3.5 h-3.5" />
              <span>Sign Out</span>
            </button>
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 overflow-x-hidden">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

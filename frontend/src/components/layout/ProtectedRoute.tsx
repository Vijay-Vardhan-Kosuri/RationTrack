import { Navigate, Outlet } from "react-router-dom";
import { useAuthStore } from "../../store/authStore";
import type { RoleCode } from "../../types";

interface ProtectedRouteProps {
  allowedRoles?: RoleCode[];
}

export function ProtectedRoute({ allowedRoles }: ProtectedRouteProps) {
  const { isAuthenticated, hasRole } = useAuthStore();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (allowedRoles && !hasRole(...allowedRoles)) {
    return (
      <div className="max-w-lg mx-auto mt-12 p-6 bg-white border border-rose-200 rounded text-center">
        <h2 className="text-lg font-semibold text-rose-800">Access Restricted</h2>
        <p className="text-sm text-slate-600 mt-1">
          Your role does not have permission to view this module.
        </p>
      </div>
    );
  }

  return <Outlet />;
}

import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  CreditCard,
  MessageSquareWarning,
  Package,
  ShoppingBag,
  Store,
  Users,
  Warehouse,
} from "lucide-react";
import { apiClient } from "../../api/client";
import { ErrorBanner } from "../../components/common/ErrorBanner";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { useAuthStore } from "../../store/authStore";
import type { DashboardData } from "../../types";
import { formatNumber } from "../../utils/formatters";

export function DashboardPage() {
  const { user } = useAuthStore();
  const { data, isLoading, isError } = useQuery({
    queryKey: ["dashboard-summary"],
    queryFn: async () => {
      const res = await apiClient.get<DashboardData>("/reports/dashboard/");
      return res.data;
    },
  });

  if (isLoading) return <LoadingSpinner label="Loading operational dashboard..." />;
  if (isError || !data) return <ErrorBanner message="Unable to load dashboard metrics." />;

  const { kpis, charts } = data;

  const cards = [
    { label: "Total Beneficiaries", value: kpis.total_beneficiaries, icon: Users },
    { label: "Active Ration Cards", value: kpis.active_ration_cards, icon: CreditCard },
    { label: "Fair Price Shops", value: kpis.total_shops, icon: Store },
    { label: "Warehouses", value: kpis.total_warehouses, icon: Warehouse },
    { label: "Completed Distributions", value: kpis.total_distributions, icon: ShoppingBag },
    { label: "Warehouse Stock (Units)", value: kpis.total_warehouse_stock, icon: Package },
    { label: "Shop Stock (Units)", value: kpis.total_shop_stock, icon: Package },
    { label: "Pending Grievances", value: kpis.pending_grievances, icon: MessageSquareWarning },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Operational Dashboard</h1>
          <p className="text-xs text-slate-500 mt-0.5">
            Signed in as {user?.full_name} ({user?.role_code.replace(/_/g, " ")}) &middot; Period: {data.current_month}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="bg-white border border-slate-200 rounded p-4 flex items-start justify-between">
              <div>
                <p className="text-xs font-medium text-slate-500">{c.label}</p>
                <p className="text-2xl font-bold text-slate-900 mt-1">{formatNumber(c.value ?? 0)}</p>
              </div>
              <div className="p-2 bg-slate-100 rounded text-gov-slate">
                <Icon className="w-4 h-4" />
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white border border-slate-200 rounded p-4">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Warehouse Stock by Commodity</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={charts.warehouse_stock_by_commodity}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="commodity" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="quantity" fill="#1e3a5f" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded p-4">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Distributed Quantities by Commodity</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={charts.distribution_by_commodity}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="commodity" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="quantity" fill="#0f766e" radius={[3, 3, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}

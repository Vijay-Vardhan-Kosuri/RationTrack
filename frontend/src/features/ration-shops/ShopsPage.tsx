import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { StatusBadge } from "../../components/common/StatusBadge";
import type { PaginatedResponse } from "../../types";
import { formatNumber } from "../../utils/formatters";

interface ShopRow {
  id: number;
  shop_code: string;
  name: string;
  district_name: string;
  mandal_name: string;
  village_name: string;
  dealer_name?: string;
  inspector_name?: string;
  status: string;
}

interface ShopStockRow {
  id: number;
  shop_code: string;
  shop_name: string;
  commodity_name: string;
  commodity_unit: string;
  quantity_available: string;
  is_low_stock: boolean;
}

export function ShopsPage() {
  const { data: shops, isLoading } = useQuery({
    queryKey: ["shops"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<ShopRow>>("/shops/shops/?page_size=50")).data,
  });

  const { data: shopStock } = useQuery({
    queryKey: ["shop-stock"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<ShopStockRow>>("/inventory/shop-stock/?page_size=100")).data,
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-slate-900">Fair Price Shops</h1>
        <p className="text-xs text-slate-500">View Fair Price Shops, assigned dealers, inspectors, and live shop stock.</p>
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : !shops?.results.length ? (
        <EmptyState />
      ) : (
        <div className="bg-white border border-slate-200 rounded overflow-hidden">
          <table className="w-full text-left border-collapse text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-600">
              <tr>
                <th className="py-2.5 px-4">Shop Code</th>
                <th className="py-2.5 px-4">Shop Name</th>
                <th className="py-2.5 px-4">Location</th>
                <th className="py-2.5 px-4">Dealer</th>
                <th className="py-2.5 px-4">Inspector</th>
                <th className="py-2.5 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {shops.results.map((s) => (
                <tr key={s.id} className="hover:bg-slate-50">
                  <td className="py-2.5 px-4 font-mono text-xs">{s.shop_code}</td>
                  <td className="py-2.5 px-4 font-medium">{s.name}</td>
                  <td className="py-2.5 px-4 text-xs">{s.village_name}, {s.mandal_name}, {s.district_name}</td>
                  <td className="py-2.5 px-4 text-xs">{s.dealer_name || "Unassigned"}</td>
                  <td className="py-2.5 px-4 text-xs">{s.inspector_name || "Unassigned"}</td>
                  <td className="py-2.5 px-4"><StatusBadge status={s.status} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="bg-white border border-slate-200 rounded overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase text-slate-600">
          Shop-Level Inventory
        </div>
        <table className="w-full text-left border-collapse text-sm">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs text-slate-600">
            <tr>
              <th className="py-2.5 px-4">Shop</th>
              <th className="py-2.5 px-4">Commodity</th>
              <th className="py-2.5 px-4">Available Quantity</th>
              <th className="py-2.5 px-4">Stock Health</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {shopStock?.results.map((st) => (
              <tr key={st.id} className="hover:bg-slate-50">
                <td className="py-2.5 px-4 font-medium">{st.shop_code} - {st.shop_name}</td>
                <td className="py-2.5 px-4">{st.commodity_name}</td>
                <td className="py-2.5 px-4 font-semibold">{formatNumber(st.quantity_available)} {st.commodity_unit}</td>
                <td className="py-2.5 px-4"><StatusBadge status={st.is_low_stock ? "SUSPENDED" : "ACTIVE"} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PackagePlus } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";
import { formatNumber } from "../../utils/formatters";

interface WarehouseRow {
  id: number;
  code: string;
  name: string;
  district_name: string;
  address: string;
  capacity_mt: string;
  manager_name?: string;
  is_active: boolean;
}

interface WarehouseStockRow {
  id: number;
  warehouse: number;
  warehouse_code: string;
  warehouse_name: string;
  commodity_name: string;
  commodity_unit: string;
  quantity_available: string;
  reorder_level: string;
  is_low_stock: boolean;
}

export function WarehousesPage() {
  const [incomingOpen, setIncomingOpen] = useState(false);
  const [warehouseId, setWarehouseId] = useState("");
  const [commodityId, setCommodityId] = useState("");
  const [quantity, setQuantity] = useState("500");
  const [notes, setNotes] = useState("");

  const { hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data: warehouses, isLoading } = useQuery({
    queryKey: ["warehouses"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<WarehouseRow>>("/warehouses/warehouses/?page_size=50")).data,
  });

  const { data: stock } = useQuery({
    queryKey: ["warehouse-stock"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<WarehouseStockRow>>("/inventory/warehouse-stock/?page_size=100")).data,
  });

  const { data: commodities } = useQuery({
    queryKey: ["commodities-lookup"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<{ id: number; name: string; unit: string }>>("/commodities/items/?page_size=50")).data.results,
  });

  const incomingMutation = useMutation({
    mutationFn: () =>
      apiClient.post("/inventory/warehouse-stock/record-incoming/", {
        warehouse: Number(warehouseId),
        commodity: Number(commodityId),
        quantity,
        notes,
      }),
    onSuccess: () => {
      addToast("success", "Incoming warehouse stock recorded.");
      setIncomingOpen(false);
      setQuantity("500");
      setNotes("");
      qc.invalidateQueries({ queryKey: ["warehouse-stock"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canRecord = hasRole("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "WAREHOUSE_MANAGER");

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Warehouses & Godown Stock</h1>
          <p className="text-xs text-slate-500">Monitor storage capacity, commodity stock, and incoming receipts.</p>
        </div>
        {canRecord && (
          <button
            type="button"
            onClick={() => setIncomingOpen(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
          >
            <PackagePlus className="w-4 h-4" /> Record Incoming Stock
          </button>
        )}
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : !warehouses?.results.length ? (
        <EmptyState />
      ) : (
        <div className="bg-white border border-slate-200 rounded overflow-hidden">
          <div className="px-4 py-3 border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase text-slate-600">
            Registered Warehouses
          </div>
          <table className="w-full text-left border-collapse text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs text-slate-600">
              <tr>
                <th className="py-2.5 px-4">Code</th>
                <th className="py-2.5 px-4">Warehouse Name</th>
                <th className="py-2.5 px-4">District</th>
                <th className="py-2.5 px-4">Manager</th>
                <th className="py-2.5 px-4">Capacity (MT)</th>
                <th className="py-2.5 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {warehouses.results.map((w) => (
                <tr key={w.id} className="hover:bg-slate-50">
                  <td className="py-2.5 px-4 font-mono text-xs">{w.code}</td>
                  <td className="py-2.5 px-4 font-medium">{w.name}</td>
                  <td className="py-2.5 px-4 text-xs">{w.district_name}</td>
                  <td className="py-2.5 px-4 text-xs">{w.manager_name || "Unassigned"}</td>
                  <td className="py-2.5 px-4">{formatNumber(w.capacity_mt)}</td>
                  <td className="py-2.5 px-4">
                    <StatusBadge status={w.is_active ? "ACTIVE" : "INACTIVE"} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <div className="bg-white border border-slate-200 rounded overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-200 bg-slate-50 text-xs font-semibold uppercase text-slate-600">
          Warehouse Inventory Balances
        </div>
        <table className="w-full text-left border-collapse text-sm">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs text-slate-600">
            <tr>
              <th className="py-2.5 px-4">Warehouse</th>
              <th className="py-2.5 px-4">Commodity</th>
              <th className="py-2.5 px-4">Available Quantity</th>
              <th className="py-2.5 px-4">Reorder Level</th>
              <th className="py-2.5 px-4">Health</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {stock?.results.map((s) => (
              <tr key={s.id} className="hover:bg-slate-50">
                <td className="py-2.5 px-4 font-medium">{s.warehouse_code} - {s.warehouse_name}</td>
                <td className="py-2.5 px-4">{s.commodity_name}</td>
                <td className="py-2.5 px-4 font-semibold">{formatNumber(s.quantity_available)} {s.commodity_unit}</td>
                <td className="py-2.5 px-4 text-xs">{formatNumber(s.reorder_level)} {s.commodity_unit}</td>
                <td className="py-2.5 px-4">
                  <StatusBadge status={s.is_low_stock ? "SUSPENDED" : "ACTIVE"} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Modal open={incomingOpen} title="Record Incoming Warehouse Stock" onClose={() => setIncomingOpen(false)}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            incomingMutation.mutate();
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Warehouse *</label>
            <select required value={warehouseId} onChange={(e) => setWarehouseId(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
              <option value="">Select warehouse...</option>
              {warehouses?.results.map((w) => (
                <option key={w.id} value={w.id}>{w.code} - {w.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Commodity *</label>
            <select required value={commodityId} onChange={(e) => setCommodityId(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
              <option value="">Select commodity...</option>
              {commodities?.map((c) => (
                <option key={c.id} value={c.id}>{c.name} ({c.unit})</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Quantity *</label>
            <input type="number" step="0.001" min="0.001" required value={quantity} onChange={(e) => setQuantity(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Notes</label>
            <input value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="FCI consignment reference..." className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setIncomingOpen(false)} className="px-3.5 py-1.5 text-sm border border-slate-300 rounded">Cancel</button>
            <button type="submit" disabled={incomingMutation.isPending} className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Record Stock</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

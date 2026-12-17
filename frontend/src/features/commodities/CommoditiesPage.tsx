import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";
import { formatCurrency } from "../../utils/formatters";

interface CommodityRow {
  id: number;
  code: string;
  name: string;
  category: string;
  unit: string;
  base_price_per_unit: string;
  is_active: boolean;
}

export function CommoditiesPage() {
  const [open, setOpen] = useState(false);
  const [code, setCode] = useState("");
  const [name, setName] = useState("");
  const [unit, setUnit] = useState("KG");
  const [price, setPrice] = useState("1.00");

  const { hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["commodities"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<CommodityRow>>("/commodities/items/?page_size=50")).data,
  });

  const createMutation = useMutation({
    mutationFn: () =>
      apiClient.post("/commodities/items/", {
        code: code.toUpperCase(),
        name,
        unit,
        base_price_per_unit: price,
        category: "FOOD_GRAIN",
      }),
    onSuccess: () => {
      addToast("success", "Commodity registered.");
      setOpen(false);
      setCode("");
      setName("");
      qc.invalidateQueries({ queryKey: ["commodities"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canManage = hasRole("SUPER_ADMIN", "STATE_ADMIN");

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Commodities</h1>
          <p className="text-xs text-slate-500">Essential PDS commodities, units, and subsidized pricing.</p>
        </div>
        {canManage && (
          <button
            type="button"
            onClick={() => setOpen(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
          >
            <Plus className="w-4 h-4" /> Add Commodity
          </button>
        )}
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : !data?.results.length ? (
        <EmptyState />
      ) : (
        <div className="bg-white border border-slate-200 rounded overflow-hidden">
          <table className="w-full text-left border-collapse text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-600">
              <tr>
                <th className="py-2.5 px-4">Code</th>
                <th className="py-2.5 px-4">Commodity Name</th>
                <th className="py-2.5 px-4">Category</th>
                <th className="py-2.5 px-4">Unit</th>
                <th className="py-2.5 px-4">Base Price</th>
                <th className="py-2.5 px-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {data.results.map((c) => (
                <tr key={c.id} className="hover:bg-slate-50">
                  <td className="py-2.5 px-4 font-mono text-xs">{c.code}</td>
                  <td className="py-2.5 px-4 font-medium text-slate-900">{c.name}</td>
                  <td className="py-2.5 px-4 text-xs">{c.category}</td>
                  <td className="py-2.5 px-4 text-xs">{c.unit}</td>
                  <td className="py-2.5 px-4">{formatCurrency(c.base_price_per_unit)}</td>
                  <td className="py-2.5 px-4">
                    <StatusBadge status={c.is_active ? "ACTIVE" : "INACTIVE"} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Modal open={open} title="Register Commodity" onClose={() => setOpen(false)}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Code *</label>
            <input required value={code} onChange={(e) => setCode(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Name *</label>
            <input required value={name} onChange={(e) => setName(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Unit</label>
              <select value={unit} onChange={(e) => setUnit(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
                <option value="KG">Kilogram (KG)</option>
                <option value="LITRE">Litre (L)</option>
                <option value="PACKET">Packet</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Base Price (INR)</label>
              <input type="number" step="0.01" value={price} onChange={(e) => setPrice(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border border-slate-300 rounded">Cancel</button>
            <button type="submit" disabled={createMutation.isPending} className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Save</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, PackageCheck, Plus, Truck, X } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";
import { formatNumber } from "../../utils/formatters";

interface StockRequestRow {
  id: number;
  request_number: string;
  warehouse_name: string;
  shop_code: string;
  shop_name: string;
  commodity_name: string;
  commodity_unit: string;
  requested_quantity: string;
  approved_quantity: string | null;
  status: string;
  remarks: string;
}

export function StockAllocationsPage() {
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [warehouseId, setWarehouseId] = useState("");
  const [shopId, setShopId] = useState("");
  const [commodityId, setCommodityId] = useState("");
  const [quantity, setQuantity] = useState("250");
  const [remarks, setRemarks] = useState("");

  const { hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["stock-requests", page],
    queryFn: async () => (await apiClient.get<PaginatedResponse<StockRequestRow>>(`/allocations/requests/?page=${page}`)).data,
  });

  const { data: warehouses } = useQuery({
    queryKey: ["wh-lookup"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<{ id: number; code: string; name: string }>>("/warehouses/warehouses/?page_size=50")).data.results,
  });

  const { data: shops } = useQuery({
    queryKey: ["shops-lookup-alloc"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<{ id: number; shop_code: string; name: string }>>("/shops/shops/?page_size=50")).data.results,
  });

  const { data: commodities } = useQuery({
    queryKey: ["comm-lookup-alloc"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<{ id: number; name: string; unit: string }>>("/commodities/items/?page_size=50")).data.results,
  });

  const createMutation = useMutation({
    mutationFn: () =>
      apiClient.post("/allocations/requests/", {
        warehouse: Number(warehouseId),
        shop: Number(shopId),
        commodity: Number(commodityId),
        requested_quantity: quantity,
        remarks,
      }),
    onSuccess: () => {
      addToast("success", "Stock allocation request created.");
      setCreateOpen(false);
      qc.invalidateQueries({ queryKey: ["stock-requests"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const workflowMutation = useMutation({
    mutationFn: ({ id, action, body }: { id: number; action: string; body?: Record<string, unknown> }) =>
      apiClient.post(`/allocations/requests/${id}/${action}/`, body || {}),
    onSuccess: (_, vars) => {
      addToast("success", `Stock request ${vars.action.replace("-", " ")} succeeded.`);
      qc.invalidateQueries({ queryKey: ["stock-requests"] });
      qc.invalidateQueries({ queryKey: ["warehouse-stock"] });
      qc.invalidateQueries({ queryKey: ["shop-stock"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canApprove = hasRole("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER");
  const canDispatch = hasRole("SUPER_ADMIN", "DISTRICT_OFFICER", "WAREHOUSE_MANAGER");
  const canReceive = hasRole("SUPER_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "SHOP_DEALER");

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Stock Allocations & Transfers</h1>
          <p className="text-xs text-slate-500">Request, approve, dispatch, and confirm receipt of PDS stock.</p>
        </div>
        <button
          type="button"
          onClick={() => setCreateOpen(true)}
          className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
        >
          <Plus className="w-4 h-4" /> New Stock Request
        </button>
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : !data?.results.length ? (
        <EmptyState />
      ) : (
        <div className="bg-white border border-slate-200 rounded overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-600">
                <tr>
                  <th className="py-2.5 px-4">Request #</th>
                  <th className="py-2.5 px-4">Warehouse</th>
                  <th className="py-2.5 px-4">Shop</th>
                  <th className="py-2.5 px-4">Commodity</th>
                  <th className="py-2.5 px-4">Qty</th>
                  <th className="py-2.5 px-4">Status</th>
                  <th className="py-2.5 px-4 text-right">Workflow Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.results.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-50">
                    <td className="py-2.5 px-4 font-mono text-xs">{r.request_number}</td>
                    <td className="py-2.5 px-4 text-xs">{r.warehouse_name}</td>
                    <td className="py-2.5 px-4 text-xs">{r.shop_code} - {r.shop_name}</td>
                    <td className="py-2.5 px-4">{r.commodity_name}</td>
                    <td className="py-2.5 px-4 font-medium">
                      {formatNumber(r.approved_quantity || r.requested_quantity)} {r.commodity_unit}
                    </td>
                    <td className="py-2.5 px-4"><StatusBadge status={r.status} /></td>
                    <td className="py-2.5 px-4 text-right space-x-1.5 whitespace-nowrap">
                      {r.status === "PENDING" && canApprove && (
                        <>
                          <button
                            type="button"
                            onClick={() => workflowMutation.mutate({ id: r.id, action: "approve" })}
                            className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-emerald-700 text-white rounded hover:bg-emerald-800"
                          >
                            <Check className="w-3 h-3" /> Approve
                          </button>
                          <button
                            type="button"
                            onClick={() => workflowMutation.mutate({ id: r.id, action: "reject" })}
                            className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-rose-300 text-rose-700 rounded hover:bg-rose-50"
                          >
                            <X className="w-3 h-3" /> Reject
                          </button>
                        </>
                      )}
                      {r.status === "APPROVED" && canDispatch && (
                        <button
                          type="button"
                          onClick={() => workflowMutation.mutate({ id: r.id, action: "dispatch", body: { vehicle_number: "TS-09-PDS-101" } })}
                          className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-sky-700 text-white rounded hover:bg-sky-800"
                        >
                          <Truck className="w-3 h-3" /> Dispatch
                        </button>
                      )}
                      {r.status === "DISPATCHED" && canReceive && (
                        <button
                          type="button"
                          onClick={() => workflowMutation.mutate({ id: r.id, action: "confirm-receipt" })}
                          className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-teal-700 text-white rounded hover:bg-teal-800"
                        >
                          <PackageCheck className="w-3 h-3" /> Confirm Receipt
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pagination page={data.page} totalPages={data.total_pages} totalCount={data.count} onPageChange={setPage} />
        </div>
      )}

      <Modal open={createOpen} title="Create Stock Allocation Request" onClose={() => setCreateOpen(false)}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Source Warehouse *</label>
            <select required value={warehouseId} onChange={(e) => setWarehouseId(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
              <option value="">Select warehouse...</option>
              {warehouses?.map((w) => (
                <option key={w.id} value={w.id}>{w.code} - {w.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Destination Fair Price Shop *</label>
            <select required value={shopId} onChange={(e) => setShopId(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
              <option value="">Select shop...</option>
              {shops?.map((s) => (
                <option key={s.id} value={s.id}>{s.shop_code} - {s.name}</option>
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
            <label className="block text-xs font-medium text-slate-700 mb-1">Requested Quantity *</label>
            <input type="number" step="0.001" min="0.001" required value={quantity} onChange={(e) => setQuantity(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Remarks</label>
            <input value={remarks} onChange={(e) => setRemarks(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="px-3.5 py-1.5 text-sm border border-slate-300 rounded">Cancel</button>
            <button type="submit" disabled={createMutation.isPending} className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Submit Request</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

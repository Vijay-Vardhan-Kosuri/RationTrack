import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Printer, RotateCcw } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";
import { formatCurrency, formatDateTime } from "../../utils/formatters";

interface DistributionRow {
  id: number;
  transaction_reference: string;
  shop_code: string;
  shop_name: string;
  beneficiary_code: string;
  beneficiary_name: string;
  period_month: string;
  total_amount: string;
  status: string;
  created_at: string;
  items: {
    id: number;
    commodity_name: string;
    commodity_unit: string;
    quantity_distributed: string;
    unit_price: string;
    line_total: string;
  }[];
}

interface EntitlementOption {
  id: number;
  beneficiary: number;
  beneficiary_code: string;
  beneficiary_name: string;
  period_month: string;
  status: string;
  items: {
    commodity: number;
    commodity_name: string;
    commodity_unit: string;
    remaining_quantity: string;
  }[];
}

export function DistributionsPage() {
  const [page, setPage] = useState(1);
  const [createOpen, setCreateOpen] = useState(false);
  const [receipt, setReceipt] = useState<DistributionRow | null>(null);
  const [selectedEntId, setSelectedEntId] = useState("");
  const [quantities, setQuantities] = useState<Record<number, string>>({});

  const { hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["distributions", page],
    queryFn: async () => (await apiClient.get<PaginatedResponse<DistributionRow>>(`/distributions/records/?page=${page}`)).data,
  });

  const { data: entitlements } = useQuery({
    queryKey: ["entitlements-for-dist"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<EntitlementOption>>("/entitlements/monthly/?page_size=100")).data.results,
    enabled: createOpen,
  });

  const selectedEnt = entitlements?.find((e) => e.id === Number(selectedEntId));

  const distributeMutation = useMutation({
    mutationFn: () => {
      if (!selectedEnt) throw new Error("Select a beneficiary entitlement.");
      const items = Object.entries(quantities)
        .filter(([, q]) => parseFloat(q) > 0)
        .map(([commId, q]) => ({ commodity: Number(commId), quantity: q }));
      return apiClient.post("/distributions/records/", {
        beneficiary: selectedEnt.beneficiary,
        entitlement: selectedEnt.id,
        idempotency_key: `ui-${selectedEnt.id}-${Date.now()}`,
        beneficiary_confirmed: true,
        items,
      });
    },
    onSuccess: (res) => {
      addToast("success", `Distribution recorded: ${res.data.transaction_reference}`);
      setCreateOpen(false);
      setSelectedEntId("");
      setQuantities({});
      qc.invalidateQueries({ queryKey: ["distributions"] });
      qc.invalidateQueries({ queryKey: ["entitlements"] });
      qc.invalidateQueries({ queryKey: ["shop-stock"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const cancelMutation = useMutation({
    mutationFn: (id: number) =>
      apiClient.post(`/distributions/records/${id}/cancel/`, { reason: "Reversed by authorized officer" }),
    onSuccess: () => {
      addToast("info", "Distribution reversed and stock restored.");
      qc.invalidateQueries({ queryKey: ["distributions"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canDistribute = hasRole("SUPER_ADMIN", "SHOP_DEALER");
  const canCancel = hasRole("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER");

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Ration Distribution</h1>
          <p className="text-xs text-slate-500">Record atomic ration distributions, verify entitlements, and print receipts.</p>
        </div>
        {canDistribute && (
          <button
            type="button"
            onClick={() => setCreateOpen(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
          >
            <Plus className="w-4 h-4" /> Record Distribution
          </button>
        )}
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
                  <th className="py-2.5 px-4">Reference</th>
                  <th className="py-2.5 px-4">Beneficiary</th>
                  <th className="py-2.5 px-4">Shop</th>
                  <th className="py-2.5 px-4">Items</th>
                  <th className="py-2.5 px-4">Total</th>
                  <th className="py-2.5 px-4">Status</th>
                  <th className="py-2.5 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.results.map((d) => (
                  <tr key={d.id} className="hover:bg-slate-50">
                    <td className="py-2.5 px-4 font-mono text-xs">{d.transaction_reference}</td>
                    <td className="py-2.5 px-4">
                      <div className="font-medium">{d.beneficiary_name}</div>
                      <div className="text-xs text-slate-500">{d.beneficiary_code} ({d.period_month})</div>
                    </td>
                    <td className="py-2.5 px-4 text-xs">{d.shop_code}</td>
                    <td className="py-2.5 px-4 text-xs">
                      {d.items.map((it) => `${it.commodity_name}: ${it.quantity_distributed} ${it.commodity_unit}`).join(", ")}
                    </td>
                    <td className="py-2.5 px-4 font-medium">{formatCurrency(d.total_amount)}</td>
                    <td className="py-2.5 px-4"><StatusBadge status={d.status} /></td>
                    <td className="py-2.5 px-4 text-right space-x-1.5 whitespace-nowrap">
                      <button
                        type="button"
                        onClick={() => setReceipt(d)}
                        className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-slate-300 rounded hover:bg-slate-100"
                      >
                        <Printer className="w-3 h-3" /> Receipt
                      </button>
                      {canCancel && d.status === "COMPLETED" && (
                        <button
                          type="button"
                          onClick={() => cancelMutation.mutate(d.id)}
                          className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-rose-300 text-rose-700 rounded hover:bg-rose-50"
                        >
                          <RotateCcw className="w-3 h-3" /> Reverse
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

      <Modal open={createOpen} title="Record Ration Distribution" onClose={() => setCreateOpen(false)} maxWidth="max-w-xl">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            distributeMutation.mutate();
          }}
          className="space-y-4"
        >
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Select Beneficiary Entitlement *</label>
            <select
              required
              value={selectedEntId}
              onChange={(e) => {
                setSelectedEntId(e.target.value);
                setQuantities({});
              }}
              className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white"
            >
              <option value="">Choose beneficiary & month...</option>
              {entitlements?.filter((e) => e.status !== "CLAIMED").map((e) => (
                <option key={e.id} value={e.id}>
                  {e.beneficiary_code} - {e.beneficiary_name} ({e.period_month})
                </option>
              ))}
            </select>
          </div>

          {selectedEnt && (
            <div className="space-y-2 border border-slate-200 rounded p-3 bg-slate-50">
              <div className="text-xs font-semibold text-slate-700">Commodity Quantities to Distribute</div>
              {selectedEnt.items.map((it) => (
                <div key={it.commodity} className="flex items-center justify-between gap-3">
                  <div className="text-xs">
                    <span className="font-medium">{it.commodity_name}</span>
                    <span className="text-slate-500 ml-1">(Remaining: {it.remaining_quantity} {it.commodity_unit})</span>
                  </div>
                  <input
                    type="number"
                    step="0.001"
                    min="0"
                    max={it.remaining_quantity}
                    value={quantities[it.commodity] || ""}
                    onChange={(e) => setQuantities((prev) => ({ ...prev, [it.commodity]: e.target.value }))}
                    placeholder="0.000"
                    className="w-28 px-2 py-1 text-sm border border-slate-300 rounded bg-white"
                  />
                </div>
              ))}
            </div>
          )}

          <div className="flex justify-end gap-2">
            <button type="button" onClick={() => setCreateOpen(false)} className="px-3.5 py-1.5 text-sm border border-slate-300 rounded">Cancel</button>
            <button type="submit" disabled={distributeMutation.isPending} className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">
              {distributeMutation.isPending ? "Recording..." : "Confirm Distribution"}
            </button>
          </div>
        </form>
      </Modal>

      <Modal open={Boolean(receipt)} title="Official Ration Distribution Receipt" onClose={() => setReceipt(null)}>
        {receipt && (
          <div className="space-y-4">
            <div className="border border-slate-300 rounded p-4 text-xs space-y-2">
              <div className="flex justify-between font-bold text-sm border-b border-slate-200 pb-2">
                <span>Ref: {receipt.transaction_reference}</span>
                <StatusBadge status={receipt.status} />
              </div>
              <div>Beneficiary: <strong>{receipt.beneficiary_name}</strong> ({receipt.beneficiary_code})</div>
              <div>Fair Price Shop: {receipt.shop_code} - {receipt.shop_name}</div>
              <div>Date: {formatDateTime(receipt.created_at)}</div>
              <table className="w-full mt-2 border-t border-slate-200">
                <thead>
                  <tr className="text-left text-slate-500">
                    <th className="py-1">Commodity</th>
                    <th className="py-1">Qty</th>
                    <th className="py-1 text-right">Amount</th>
                  </tr>
                </thead>
                <tbody>
                  {receipt.items.map((it) => (
                    <tr key={it.id} className="border-t border-slate-100">
                      <td className="py-1">{it.commodity_name}</td>
                      <td className="py-1">{it.quantity_distributed} {it.commodity_unit}</td>
                      <td className="py-1 text-right">{formatCurrency(it.line_total)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              <div className="flex justify-between font-bold text-sm pt-2 border-t border-slate-300">
                <span>Total Payable</span>
                <span>{formatCurrency(receipt.total_amount)}</span>
              </div>
            </div>
            <div className="flex justify-end no-print">
              <button type="button" onClick={() => window.print()} className="inline-flex items-center gap-1.5 px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">
                <Printer className="w-4 h-4" /> Print Receipt
              </button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}

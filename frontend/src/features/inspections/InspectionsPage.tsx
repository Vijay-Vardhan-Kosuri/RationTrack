import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ClipboardCheck, Plus } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";
import { formatDate } from "../../utils/formatters";

interface InspectionRow {
  id: number;
  inspection_number: string;
  shop_code: string;
  shop_name: string;
  inspector_name: string;
  scheduled_date: string;
  status: string;
  compliance_status: string;
  remarks: string;
}

export function InspectionsPage() {
  const [open, setOpen] = useState(false);
  const [shopId, setShopId] = useState("");
  const [scheduledDate, setScheduledDate] = useState(() => new Date().toISOString().slice(0, 10));
  const [remarks, setRemarks] = useState("");

  const { user, hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["inspections"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<InspectionRow>>("/inspections/records/?page_size=50")).data,
  });

  const { data: shops } = useQuery({
    queryKey: ["shops-lookup-insp"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<{ id: number; shop_code: string; name: string }>>("/shops/shops/?page_size=50")).data.results,
    enabled: open,
  });

  const createMutation = useMutation({
    mutationFn: () =>
      apiClient.post("/inspections/records/", {
        shop: Number(shopId),
        inspector: user?.id,
        scheduled_date: scheduledDate,
        remarks,
      }),
    onSuccess: () => {
      addToast("success", "Inspection scheduled.");
      setOpen(false);
      qc.invalidateQueries({ queryKey: ["inspections"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const submitMutation = useMutation({
    mutationFn: (id: number) =>
      apiClient.post(`/inspections/records/${id}/submit/`, {
        status: "COMPLETED",
        compliance_status: "COMPLIANT",
        stock_verified: true,
        records_verified: true,
        remarks: "Stock and distribution registers verified.",
        checklist_items: [
          { criterion: "Stock Board Displayed", passed: true },
          { criterion: "Weighing Scale Calibrated", passed: true },
        ],
      }),
    onSuccess: () => {
      addToast("success", "Inspection report submitted.");
      qc.invalidateQueries({ queryKey: ["inspections"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canInspect = hasRole("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "PDS_INSPECTOR");

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Inspections & Compliance</h1>
          <p className="text-xs text-slate-500">Schedule Fair Price Shop inspections and record compliance findings.</p>
        </div>
        {canInspect && (
          <button
            type="button"
            onClick={() => setOpen(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
          >
            <Plus className="w-4 h-4" /> Schedule Inspection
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
                <th className="py-2.5 px-4">Inspection #</th>
                <th className="py-2.5 px-4">Shop</th>
                <th className="py-2.5 px-4">Inspector</th>
                <th className="py-2.5 px-4">Scheduled</th>
                <th className="py-2.5 px-4">Status</th>
                <th className="py-2.5 px-4">Compliance</th>
                <th className="py-2.5 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {data.results.map((i) => (
                <tr key={i.id} className="hover:bg-slate-50">
                  <td className="py-2.5 px-4 font-mono text-xs">{i.inspection_number}</td>
                  <td className="py-2.5 px-4 text-xs">{i.shop_code} - {i.shop_name}</td>
                  <td className="py-2.5 px-4 text-xs">{i.inspector_name}</td>
                  <td className="py-2.5 px-4 text-xs">{formatDate(i.scheduled_date)}</td>
                  <td className="py-2.5 px-4"><StatusBadge status={i.status} /></td>
                  <td className="py-2.5 px-4"><StatusBadge status={i.compliance_status} /></td>
                  <td className="py-2.5 px-4 text-right">
                    {canInspect && i.status === "SCHEDULED" && (
                      <button
                        type="button"
                        onClick={() => submitMutation.mutate(i.id)}
                        className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-emerald-700 text-white rounded"
                      >
                        <ClipboardCheck className="w-3 h-3" /> Submit Report
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Modal open={open} title="Schedule Shop Inspection" onClose={() => setOpen(false)}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Fair Price Shop *</label>
            <select required value={shopId} onChange={(e) => setShopId(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
              <option value="">Select shop...</option>
              {shops?.map((s) => (
                <option key={s.id} value={s.id}>{s.shop_code} - {s.name}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Scheduled Date *</label>
            <input type="date" required value={scheduledDate} onChange={(e) => setScheduledDate(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Remarks</label>
            <input value={remarks} onChange={(e) => setRemarks(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border border-slate-300 rounded">Cancel</button>
            <button type="submit" disabled={createMutation.isPending} className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Schedule</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

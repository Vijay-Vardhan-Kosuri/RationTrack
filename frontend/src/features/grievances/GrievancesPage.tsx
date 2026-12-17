import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, CheckCircle, Plus, RotateCcw } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";
import { formatDateTime } from "../../utils/formatters";

interface GrievanceRow {
  id: number;
  reference_number: string;
  beneficiary_name: string;
  shop_code?: string;
  category: string;
  priority: string;
  subject: string;
  description: string;
  status: string;
  escalated: boolean;
  resolution_notes: string;
  created_at: string;
}

export function GrievancesPage() {
  const [page, setPage] = useState(1);
  const [open, setOpen] = useState(false);
  const [category, setCategory] = useState("STOCK_UNAVAILABLE");
  const [priority, setPriority] = useState("MEDIUM");
  const [subject, setSubject] = useState("");
  const [description, setDescription] = useState("");
  const [beneficiaryId, setBeneficiaryId] = useState("");

  const { user, hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["grievances", page],
    queryFn: async () => (await apiClient.get<PaginatedResponse<GrievanceRow>>(`/grievances/records/?page=${page}`)).data,
  });

  const { data: beneficiaries } = useQuery({
    queryKey: ["beneficiaries-lookup-grv"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<{ id: number; beneficiary_code: string; full_name: string }>>("/beneficiaries/records/?page_size=50")).data.results,
    enabled: open && user?.role_code !== "BENEFICIARY",
  });

  const createMutation = useMutation({
    mutationFn: () =>
      apiClient.post("/grievances/records/", {
        ...(beneficiaryId ? { beneficiary: Number(beneficiaryId) } : {}),
        category,
        priority,
        subject,
        description,
      }),
    onSuccess: () => {
      addToast("success", "Grievance submitted.");
      setOpen(false);
      setSubject("");
      setDescription("");
      qc.invalidateQueries({ queryKey: ["grievances"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const resolveMutation = useMutation({
    mutationFn: (id: number) =>
      apiClient.post(`/grievances/records/${id}/update-status/`, {
        status: "RESOLVED",
        notes: "Issue verified and resolved by authorized officer.",
      }),
    onSuccess: () => {
      addToast("success", "Grievance marked as resolved.");
      qc.invalidateQueries({ queryKey: ["grievances"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const escalateMutation = useMutation({
    mutationFn: (id: number) => apiClient.post(`/grievances/records/${id}/escalate/`),
    onSuccess: () => {
      addToast("info", "Grievance escalated to CRITICAL.");
      qc.invalidateQueries({ queryKey: ["grievances"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const reopenMutation = useMutation({
    mutationFn: (id: number) => apiClient.post(`/grievances/records/${id}/reopen/`),
    onSuccess: () => {
      addToast("info", "Grievance reopened.");
      qc.invalidateQueries({ queryKey: ["grievances"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canResolve = hasRole("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "SHOP_DEALER", "PDS_INSPECTOR");

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Grievance Management</h1>
          <p className="text-xs text-slate-500">Submit, track, escalate, and resolve beneficiary complaints.</p>
        </div>
        <button
          type="button"
          onClick={() => setOpen(true)}
          className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
        >
          <Plus className="w-4 h-4" /> Submit Grievance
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
                  <th className="py-2.5 px-4">Ref #</th>
                  <th className="py-2.5 px-4">Subject</th>
                  <th className="py-2.5 px-4">Beneficiary</th>
                  <th className="py-2.5 px-4">Priority</th>
                  <th className="py-2.5 px-4">Status</th>
                  <th className="py-2.5 px-4">Submitted</th>
                  <th className="py-2.5 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.results.map((g) => (
                  <tr key={g.id} className="hover:bg-slate-50">
                    <td className="py-2.5 px-4 font-mono text-xs">{g.reference_number}</td>
                    <td className="py-2.5 px-4">
                      <div className="font-medium text-slate-900">{g.subject}</div>
                      <div className="text-xs text-slate-500 line-clamp-1">{g.description}</div>
                    </td>
                    <td className="py-2.5 px-4 text-xs">{g.beneficiary_name}</td>
                    <td className="py-2.5 px-4 text-xs font-medium">{g.priority}</td>
                    <td className="py-2.5 px-4"><StatusBadge status={g.status} /></td>
                    <td className="py-2.5 px-4 text-xs text-slate-500">{formatDateTime(g.created_at)}</td>
                    <td className="py-2.5 px-4 text-right space-x-1.5 whitespace-nowrap">
                      {canResolve && g.status !== "RESOLVED" && (
                        <>
                          <button
                            type="button"
                            onClick={() => resolveMutation.mutate(g.id)}
                            className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-emerald-700 text-white rounded"
                          >
                            <CheckCircle className="w-3 h-3" /> Resolve
                          </button>
                          {!g.escalated && (
                            <button
                              type="button"
                              onClick={() => escalateMutation.mutate(g.id)}
                              className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-amber-300 text-amber-800 rounded"
                            >
                              <AlertTriangle className="w-3 h-3" /> Escalate
                            </button>
                          )}
                        </>
                      )}
                      {g.status === "RESOLVED" && (
                        <button
                          type="button"
                          onClick={() => reopenMutation.mutate(g.id)}
                          className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-slate-300 rounded"
                        >
                          <RotateCcw className="w-3 h-3" /> Reopen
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

      <Modal open={open} title="Submit Grievance" onClose={() => setOpen(false)}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          {user?.role_code !== "BENEFICIARY" && (
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Beneficiary *</label>
              <select required value={beneficiaryId} onChange={(e) => setBeneficiaryId(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
                <option value="">Select beneficiary...</option>
                {beneficiaries?.map((b) => (
                  <option key={b.id} value={b.id}>{b.beneficiary_code} - {b.full_name}</option>
                ))}
              </select>
            </div>
          )}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Category</label>
              <select value={category} onChange={(e) => setCategory(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
                <option value="STOCK_UNAVAILABLE">Stock Unavailable</option>
                <option value="SHORT_WEIGHT">Short Weight</option>
                <option value="QUALITY_ISSUE">Quality Issue</option>
                <option value="CARD_ISSUE">Ration Card Issue</option>
                <option value="OVERCHARGING">Overcharging</option>
                <option value="OTHER">Other</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Priority</label>
              <select value={priority} onChange={(e) => setPriority(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
                <option value="LOW">Low</option>
                <option value="MEDIUM">Medium</option>
                <option value="HIGH">High</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Subject *</label>
            <input required value={subject} onChange={(e) => setSubject(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Description *</label>
            <textarea required rows={3} value={description} onChange={(e) => setDescription(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border border-slate-300 rounded">Cancel</button>
            <button type="submit" disabled={createMutation.isPending} className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Submit</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

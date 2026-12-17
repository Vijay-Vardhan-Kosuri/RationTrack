import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Printer, RefreshCw, Search, ShieldAlert } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { ErrorBanner } from "../../components/common/ErrorBanner";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";
import { formatDate } from "../../utils/formatters";

interface RationCardRow {
  id: number;
  card_number: string;
  household_code: string;
  head_name: string;
  member_count: number;
  category_code: string;
  category_name: string;
  status: string;
  issued_date: string | null;
  expiry_date: string | null;
}

export function RationCardsPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [digitalCard, setDigitalCard] = useState<RationCardRow | null>(null);

  const { hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const queryClient = useQueryClient();

  const { data, isLoading, isError } = useQuery({
    queryKey: ["ration-cards", page, search, statusFilter],
    queryFn: async () => {
      const params = new URLSearchParams({ page: String(page) });
      if (search) params.set("search", search);
      if (statusFilter) params.set("status", statusFilter);
      return (await apiClient.get<PaginatedResponse<RationCardRow>>(`/ration-cards/cards/?${params}`)).data;
    },
  });

  const actionMutation = useMutation({
    mutationFn: ({ id, action }: { id: number; action: string }) =>
      apiClient.post(`/ration-cards/cards/${id}/${action}/`),
    onSuccess: (_, vars) => {
      addToast("success", `Ration card ${vars.action} completed.`);
      queryClient.invalidateQueries({ queryKey: ["ration-cards"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canManage = hasRole("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER");

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-slate-900">Ration Cards</h1>
        <p className="text-xs text-slate-500">Manage ration card approvals, renewals, suspensions, and digital cards.</p>
      </div>

      <div className="bg-white border border-slate-200 rounded p-3 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            placeholder="Search card number or head of household..."
            className="w-full pl-9 pr-3 py-1.5 text-sm border border-slate-300 rounded"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => {
            setStatusFilter(e.target.value);
            setPage(1);
          }}
          className="px-3 py-1.5 text-sm border border-slate-300 rounded bg-white"
        >
          <option value="">All Statuses</option>
          <option value="PENDING">Pending</option>
          <option value="ACTIVE">Active</option>
          <option value="SUSPENDED">Suspended</option>
          <option value="REJECTED">Rejected</option>
        </select>
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : isError ? (
        <ErrorBanner message="Failed to load ration cards." />
      ) : !data?.results.length ? (
        <EmptyState />
      ) : (
        <div className="bg-white border border-slate-200 rounded overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-600">
                <tr>
                  <th className="py-2.5 px-4">Card Number</th>
                  <th className="py-2.5 px-4">Household Head</th>
                  <th className="py-2.5 px-4">Category</th>
                  <th className="py-2.5 px-4">Members</th>
                  <th className="py-2.5 px-4">Expiry</th>
                  <th className="py-2.5 px-4">Status</th>
                  <th className="py-2.5 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.results.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50">
                    <td className="py-2.5 px-4 font-mono text-xs font-medium">{c.card_number}</td>
                    <td className="py-2.5 px-4">{c.head_name}</td>
                    <td className="py-2.5 px-4 text-xs">{c.category_code}</td>
                    <td className="py-2.5 px-4">{c.member_count}</td>
                    <td className="py-2.5 px-4 text-xs">{formatDate(c.expiry_date)}</td>
                    <td className="py-2.5 px-4">
                      <StatusBadge status={c.status} />
                    </td>
                    <td className="py-2.5 px-4 text-right space-x-1.5 whitespace-nowrap">
                      <button
                        type="button"
                        onClick={() => setDigitalCard(c)}
                        className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-slate-300 rounded hover:bg-slate-100"
                      >
                        <Printer className="w-3 h-3" /> Digital Card
                      </button>
                      {canManage && c.status === "PENDING" && (
                        <button
                          type="button"
                          onClick={() => actionMutation.mutate({ id: c.id, action: "approve" })}
                          className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-emerald-700 text-white rounded hover:bg-emerald-800"
                        >
                          <Check className="w-3 h-3" /> Approve
                        </button>
                      )}
                      {canManage && c.status === "ACTIVE" && (
                        <>
                          <button
                            type="button"
                            onClick={() => actionMutation.mutate({ id: c.id, action: "renew" })}
                            className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-slate-300 rounded hover:bg-slate-100"
                          >
                            <RefreshCw className="w-3 h-3" /> Renew
                          </button>
                          <button
                            type="button"
                            onClick={() => actionMutation.mutate({ id: c.id, action: "suspend" })}
                            className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-rose-300 text-rose-700 rounded hover:bg-rose-50"
                          >
                            <ShieldAlert className="w-3 h-3" /> Suspend
                          </button>
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pagination
            page={data.page}
            totalPages={data.total_pages}
            totalCount={data.count}
            onPageChange={setPage}
          />
        </div>
      )}

      <Modal open={Boolean(digitalCard)} title="Digital Ration Card" onClose={() => setDigitalCard(null)}>
        {digitalCard && (
          <div className="space-y-4">
            <div className="border-2 border-gov-navy rounded p-4 bg-slate-50">
              <div className="flex items-center justify-between border-b border-slate-300 pb-2 mb-3">
                <div>
                  <div className="text-xs font-bold uppercase text-gov-navy">Government PDS Digital Card</div>
                  <div className="text-sm font-mono font-bold">{digitalCard.card_number}</div>
                </div>
                <StatusBadge status={digitalCard.status} />
              </div>
              <dl className="grid grid-cols-2 gap-2 text-xs">
                <div>
                  <dt className="text-slate-500">Head of Household</dt>
                  <dd className="font-semibold text-slate-900">{digitalCard.head_name}</dd>
                </div>
                <div>
                  <dt className="text-slate-500">Category</dt>
                  <dd className="font-semibold text-slate-900">{digitalCard.category_name}</dd>
                </div>
                <div>
                  <dt className="text-slate-500">Household Members</dt>
                  <dd className="font-semibold text-slate-900">{digitalCard.member_count}</dd>
                </div>
                <div>
                  <dt className="text-slate-500">Valid Until</dt>
                  <dd className="font-semibold text-slate-900">{formatDate(digitalCard.expiry_date)}</dd>
                </div>
              </dl>
            </div>
            <div className="flex justify-end gap-2 no-print">
              <button
                type="button"
                onClick={() => window.print()}
                className="inline-flex items-center gap-1.5 px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded"
              >
                <Printer className="w-4 h-4" /> Print Card
              </button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}

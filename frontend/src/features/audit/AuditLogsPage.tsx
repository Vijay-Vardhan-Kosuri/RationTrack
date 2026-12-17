import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search } from "lucide-react";
import { apiClient } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import type { PaginatedResponse } from "../../types";
import { formatDateTime } from "../../utils/formatters";

interface AuditRow {
  id: number;
  actor_email: string;
  actor_role: string;
  action: string;
  target_model: string;
  target_id: string;
  reference_id: string;
  ip_address: string | null;
  created_at: string;
}

export function AuditLogsPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["audit-logs", page, search],
    queryFn: async () => {
      const params = new URLSearchParams({ page: String(page) });
      if (search) params.set("search", search);
      return (await apiClient.get<PaginatedResponse<AuditRow>>(`/audit/logs/?${params}`)).data;
    },
  });

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-slate-900">Audit & Activity Logs</h1>
        <p className="text-xs text-slate-500">Immutable record of authentication, RBAC, inventory, and distribution events.</p>
      </div>

      <div className="bg-white border border-slate-200 rounded p-3">
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(1);
            }}
            placeholder="Search by actor email, action, target model, or reference ID..."
            className="w-full pl-9 pr-3 py-1.5 text-sm border border-slate-300 rounded"
          />
        </div>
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
                  <th className="py-2.5 px-4">Timestamp</th>
                  <th className="py-2.5 px-4">Actor</th>
                  <th className="py-2.5 px-4">Action</th>
                  <th className="py-2.5 px-4">Target</th>
                  <th className="py-2.5 px-4">Reference</th>
                  <th className="py-2.5 px-4">IP Address</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.results.map((a) => (
                  <tr key={a.id} className="hover:bg-slate-50">
                    <td className="py-2.5 px-4 text-xs text-slate-500">{formatDateTime(a.created_at)}</td>
                    <td className="py-2.5 px-4 text-xs">
                      <div className="font-medium text-slate-900">{a.actor_email || "System"}</div>
                      <div className="text-[10px] text-slate-500">{a.actor_role}</div>
                    </td>
                    <td className="py-2.5 px-4 font-mono text-xs">{a.action}</td>
                    <td className="py-2.5 px-4 text-xs">{a.target_model} #{a.target_id}</td>
                    <td className="py-2.5 px-4 font-mono text-xs">{a.reference_id || "—"}</td>
                    <td className="py-2.5 px-4 text-xs">{a.ip_address || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pagination page={data.page} totalPages={data.total_pages} totalCount={data.count} onPageChange={setPage} />
        </div>
      )}
    </div>
  );
}

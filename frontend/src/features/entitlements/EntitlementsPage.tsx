import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CalendarPlus } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";

interface EntitlementRow {
  id: number;
  beneficiary_code: string;
  beneficiary_name: string;
  scheme_name: string;
  period_month: string;
  status: string;
  items: {
    id: number;
    commodity_name: string;
    commodity_unit: string;
    entitled_quantity: string;
    claimed_quantity: string;
    remaining_quantity: string;
  }[];
}

export function EntitlementsPage() {
  const [page, setPage] = useState(1);
  const [periodMonth, setPeriodMonth] = useState(() => new Date().toISOString().slice(0, 7));
  const { hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["entitlements", page],
    queryFn: async () => (await apiClient.get<PaginatedResponse<EntitlementRow>>(`/entitlements/monthly/?page=${page}`)).data,
  });

  const generateMutation = useMutation({
    mutationFn: () => apiClient.post("/entitlements/monthly/generate/", { period_month: periodMonth }),
    onSuccess: (res) => {
      addToast("success", `Generated ${res.data.created} entitlements for ${res.data.period_month} (skipped ${res.data.skipped}).`);
      qc.invalidateQueries({ queryKey: ["entitlements"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canGenerate = hasRole("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER");

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Monthly Ration Entitlements</h1>
          <p className="text-xs text-slate-500">Scheme-based commodity entitlements calculated per household and category.</p>
        </div>
        {canGenerate && (
          <div className="flex items-center gap-2">
            <input
              type="month"
              value={periodMonth}
              onChange={(e) => setPeriodMonth(e.target.value)}
              className="px-3 py-1.5 text-sm border border-slate-300 rounded bg-white"
            />
            <button
              type="button"
              onClick={() => generateMutation.mutate()}
              disabled={generateMutation.isPending}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
            >
              <CalendarPlus className="w-4 h-4" />
              {generateMutation.isPending ? "Generating..." : "Generate Entitlements"}
            </button>
          </div>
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
                  <th className="py-2.5 px-4">Period</th>
                  <th className="py-2.5 px-4">Beneficiary</th>
                  <th className="py-2.5 px-4">Scheme</th>
                  <th className="py-2.5 px-4">Commodity Breakdown (Remaining / Entitled)</th>
                  <th className="py-2.5 px-4">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.results.map((ent) => (
                  <tr key={ent.id} className="hover:bg-slate-50">
                    <td className="py-2.5 px-4 font-mono text-xs">{ent.period_month}</td>
                    <td className="py-2.5 px-4">
                      <div className="font-medium text-slate-900">{ent.beneficiary_name}</div>
                      <div className="text-xs text-slate-500">{ent.beneficiary_code}</div>
                    </td>
                    <td className="py-2.5 px-4 text-xs">{ent.scheme_name}</td>
                    <td className="py-2.5 px-4">
                      <div className="flex flex-wrap gap-1.5">
                        {ent.items.map((it) => (
                          <span key={it.id} className="px-2 py-0.5 text-xs bg-slate-100 border border-slate-200 rounded">
                            {it.commodity_name}: <strong>{it.remaining_quantity}</strong> / {it.entitled_quantity} {it.commodity_unit}
                          </span>
                        ))}
                      </div>
                    </td>
                    <td className="py-2.5 px-4"><StatusBadge status={ent.status} /></td>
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

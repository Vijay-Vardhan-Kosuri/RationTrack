import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search } from "lucide-react";
import { apiClient } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge";
import type { PaginatedResponse } from "../../types";
import { formatDateTime, formatNumber } from "../../utils/formatters";

interface TransactionRow {
  id: number;
  reference_number: string;
  transaction_type: string;
  shop_code?: string;
  warehouse_name?: string;
  beneficiary_name?: string;
  commodity_name?: string;
  commodity_unit?: string;
  quantity: string;
  previous_balance: string;
  updated_balance: string;
  status: string;
  created_at: string;
}

export function TransactionsPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [txType, setTxType] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["transactions", page, search, txType],
    queryFn: async () => {
      const params = new URLSearchParams({ page: String(page) });
      if (search) params.set("search", search);
      if (txType) params.set("transaction_type", txType);
      return (await apiClient.get<PaginatedResponse<TransactionRow>>(`/transactions/ledger/?${params}`)).data;
    },
  });

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-slate-900">Transaction History</h1>
        <p className="text-xs text-slate-500">Traceable ledger of stock receipts, transfers, allocations, and distributions.</p>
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
            placeholder="Search reference number or notes..."
            className="w-full pl-9 pr-3 py-1.5 text-sm border border-slate-300 rounded"
          />
        </div>
        <select
          value={txType}
          onChange={(e) => {
            setTxType(e.target.value);
            setPage(1);
          }}
          className="px-3 py-1.5 text-sm border border-slate-300 rounded bg-white"
        >
          <option value="">All Transaction Types</option>
          <option value="STOCK_RECEIVED">Stock Received</option>
          <option value="STOCK_ALLOCATED">Stock Allocated</option>
          <option value="STOCK_TRANSFERRED">Stock Transferred</option>
          <option value="RATION_DISTRIBUTED">Ration Distributed</option>
          <option value="DISTRIBUTION_REVERSED">Distribution Reversed</option>
          <option value="ENTITLEMENT_GENERATED">Entitlement Generated</option>
        </select>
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
                  <th className="py-2.5 px-4">Type</th>
                  <th className="py-2.5 px-4">Location / Party</th>
                  <th className="py-2.5 px-4">Commodity</th>
                  <th className="py-2.5 px-4">Qty</th>
                  <th className="py-2.5 px-4">Balance (Prev → New)</th>
                  <th className="py-2.5 px-4">Date</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.results.map((t) => (
                  <tr key={t.id} className="hover:bg-slate-50">
                    <td className="py-2.5 px-4 font-mono text-xs">{t.reference_number}</td>
                    <td className="py-2.5 px-4"><StatusBadge status={t.transaction_type} /></td>
                    <td className="py-2.5 px-4 text-xs">
                      {t.beneficiary_name || t.shop_code || t.warehouse_name || "System"}
                    </td>
                    <td className="py-2.5 px-4 text-xs">{t.commodity_name || "—"}</td>
                    <td className="py-2.5 px-4 font-medium">{formatNumber(t.quantity)} {t.commodity_unit || ""}</td>
                    <td className="py-2.5 px-4 text-xs">{formatNumber(t.previous_balance)} → {formatNumber(t.updated_balance)}</td>
                    <td className="py-2.5 px-4 text-xs text-slate-500">{formatDateTime(t.created_at)}</td>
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

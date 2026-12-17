import { Download, FileSpreadsheet, FileText, Printer } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { apiClient, extractErrorMessage } from "../../api/client";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { useToastStore } from "../../store/toastStore";
import type { DashboardData } from "../../types";
import { formatNumber } from "../../utils/formatters";

export function ReportsPage() {
  const { addToast } = useToastStore();

  const { data, isLoading } = useQuery({
    queryKey: ["reports-summary"],
    queryFn: async () => (await apiClient.get<DashboardData>("/reports/dashboard/")).data,
  });

  const handleDownload = async (format: "csv" | "xlsx" | "pdf") => {
    try {
      const res = await apiClient.get(`/reports/export/distributions/?export_format=${format}`, {
        responseType: "blob",
      });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `rationtrack_distributions.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      addToast("success", `Exported ${format.toUpperCase()} report.`);
    } catch (err) {
      addToast("error", extractErrorMessage(err));
    }
  };

  if (isLoading) return <LoadingSpinner />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Operational Reports & Exports</h1>
          <p className="text-xs text-slate-500">Export live distribution and inventory data in CSV, Excel, or PDF.</p>
        </div>
        <div className="flex flex-wrap gap-2 no-print">
          <button
            type="button"
            onClick={() => handleDownload("csv")}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border border-slate-300 bg-white rounded hover:bg-slate-50"
          >
            <Download className="w-3.5 h-3.5" /> Export CSV
          </button>
          <button
            type="button"
            onClick={() => handleDownload("xlsx")}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border border-slate-300 bg-white rounded hover:bg-slate-50"
          >
            <FileSpreadsheet className="w-3.5 h-3.5" /> Export Excel
          </button>
          <button
            type="button"
            onClick={() => handleDownload("pdf")}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-gov-navy text-white rounded hover:bg-gov-slate"
          >
            <FileText className="w-3.5 h-3.5" /> Export PDF
          </button>
          <button
            type="button"
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border border-slate-300 bg-white rounded hover:bg-slate-50"
          >
            <Printer className="w-3.5 h-3.5" /> Print
          </button>
        </div>
      </div>

      {data && (
        <div className="bg-white border border-slate-200 rounded p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">System Summary ({data.current_month})</h2>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm">
            {Object.entries(data.kpis).map(([k, v]) => (
              <div key={k} className="p-3 bg-slate-50 border border-slate-200 rounded">
                <div className="text-xs text-slate-500 capitalize">{k.replace(/_/g, " ")}</div>
                <div className="text-lg font-bold text-slate-900 mt-0.5">{formatNumber(v)}</div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

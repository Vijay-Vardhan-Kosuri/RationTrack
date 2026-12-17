interface StatusBadgeProps {
  status: string;
}

const COLOR_MAP: Record<string, string> = {
  ACTIVE: "bg-emerald-50 text-emerald-700 border-emerald-200",
  APPROVED: "bg-emerald-50 text-emerald-700 border-emerald-200",
  COMPLETED: "bg-emerald-50 text-emerald-700 border-emerald-200",
  RECEIVED: "bg-emerald-50 text-emerald-700 border-emerald-200",
  RESOLVED: "bg-emerald-50 text-emerald-700 border-emerald-200",
  COMPLIANT: "bg-emerald-50 text-emerald-700 border-emerald-200",
  CLAIMED: "bg-emerald-50 text-emerald-700 border-emerald-200",
  PENDING: "bg-amber-50 text-amber-800 border-amber-200",
  SUBMITTED: "bg-amber-50 text-amber-800 border-amber-200",
  SCHEDULED: "bg-amber-50 text-amber-800 border-amber-200",
  PARTIALLY_CLAIMED: "bg-sky-50 text-sky-700 border-sky-200",
  DISPATCHED: "bg-sky-50 text-sky-700 border-sky-200",
  UNDER_REVIEW: "bg-sky-50 text-sky-700 border-sky-200",
  IN_PROGRESS: "bg-sky-50 text-sky-700 border-sky-200",
  REOPENED: "bg-orange-50 text-orange-700 border-orange-200",
  MINOR_IRREGULARITY: "bg-orange-50 text-orange-700 border-orange-200",
  REJECTED: "bg-rose-50 text-rose-700 border-rose-200",
  CANCELLED: "bg-rose-50 text-rose-700 border-rose-200",
  SUSPENDED: "bg-rose-50 text-rose-700 border-rose-200",
  DEACTIVATED: "bg-slate-100 text-slate-600 border-slate-300",
  INACTIVE: "bg-slate-100 text-slate-600 border-slate-300",
  MAJOR_VIOLATION: "bg-rose-50 text-rose-700 border-rose-200",
};

export function StatusBadge({ status }: StatusBadgeProps) {
  const cls = COLOR_MAP[status] || "bg-slate-100 text-slate-700 border-slate-200";
  return (
    <span className={`inline-flex items-center px-2 py-0.5 text-xs font-medium border rounded ${cls}`}>
      {status.replace(/_/g, " ")}
    </span>
  );
}

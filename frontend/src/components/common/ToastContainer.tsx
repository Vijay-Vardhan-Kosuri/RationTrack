import { CheckCircle2, Info, X, XCircle } from "lucide-react";
import { useToastStore } from "../../store/toastStore";

export function ToastContainer() {
  const { toasts, removeToast } = useToastStore();
  if (toasts.length === 0) return null;

  return (
    <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-2 max-w-sm w-full no-print">
      {toasts.map((t) => {
        const bg =
          t.type === "success"
            ? "bg-emerald-900 text-white border-emerald-700"
            : t.type === "error"
            ? "bg-rose-900 text-white border-rose-700"
            : "bg-slate-800 text-white border-slate-700";
        const Icon = t.type === "success" ? CheckCircle2 : t.type === "error" ? XCircle : Info;
        return (
          <div
            key={t.id}
            role="alert"
            className={`flex items-start gap-2.5 px-3.5 py-2.5 rounded border shadow-lg text-sm ${bg}`}
          >
            <Icon className="w-4 h-4 mt-0.5 shrink-0" />
            <span className="flex-1">{t.message}</span>
            <button
              type="button"
              aria-label="Dismiss notification"
              onClick={() => removeToast(t.id)}
              className="opacity-75 hover:opacity-100"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        );
      })}
    </div>
  );
}

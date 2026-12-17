import { Loader2 } from "lucide-react";

export function LoadingSpinner({ label = "Loading records..." }: { label?: string }) {
  return (
    <div className="flex items-center justify-center py-12 text-slate-500 gap-2">
      <Loader2 className="w-5 h-5 animate-spin text-gov-slate" />
      <span className="text-sm">{label}</span>
    </div>
  );
}

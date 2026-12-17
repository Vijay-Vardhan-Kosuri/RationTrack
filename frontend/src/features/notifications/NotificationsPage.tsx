import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCheck } from "lucide-react";
import { apiClient } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { StatusBadge } from "../../components/common/StatusBadge";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";
import { formatDateTime } from "../../utils/formatters";

interface NotificationRow {
  id: number;
  title: string;
  message: string;
  category: string;
  reference_id: string;
  is_read: boolean;
  created_at: string;
}

export function NotificationsPage() {
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["notifications-list"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<NotificationRow>>("/notifications/items/?page_size=50")).data,
  });

  const markRead = useMutation({
    mutationFn: (id: number) => apiClient.post(`/notifications/items/${id}/mark-read/`),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["notifications-list"] });
      qc.invalidateQueries({ queryKey: ["unread-notifications-count"] });
    },
  });

  const markAllRead = useMutation({
    mutationFn: () => apiClient.post("/notifications/items/mark-all-read/"),
    onSuccess: () => {
      addToast("success", "All notifications marked as read.");
      qc.invalidateQueries({ queryKey: ["notifications-list"] });
      qc.invalidateQueries({ queryKey: ["unread-notifications-count"] });
    },
  });

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Notifications</h1>
          <p className="text-xs text-slate-500">System alerts, stock allocations, and grievance updates.</p>
        </div>
        <button
          type="button"
          onClick={() => markAllRead.mutate()}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border border-slate-300 bg-white rounded hover:bg-slate-50"
        >
          <CheckCheck className="w-3.5 h-3.5" /> Mark All Read
        </button>
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : !data?.results.length ? (
        <EmptyState title="No notifications" description="You are all caught up." />
      ) : (
        <div className="space-y-2">
          {data.results.map((n) => (
            <div
              key={n.id}
              className={`p-4 border rounded flex items-start justify-between gap-4 ${
                n.is_read ? "bg-white border-slate-200" : "bg-sky-50/50 border-sky-200"
              }`}
            >
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold text-slate-900">{n.title}</span>
                  <StatusBadge status={n.category} />
                </div>
                <p className="text-xs text-slate-600 mt-1">{n.message}</p>
                <p className="text-[11px] text-slate-400 mt-1">{formatDateTime(n.created_at)}</p>
              </div>
              {!n.is_read && (
                <button
                  type="button"
                  onClick={() => markRead.mutate(n.id)}
                  className="px-2.5 py-1 text-xs border border-slate-300 bg-white rounded hover:bg-slate-50 shrink-0"
                >
                  Mark Read
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

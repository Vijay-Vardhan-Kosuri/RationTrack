import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ShieldCheck } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Modal } from "../../components/dialogs/Modal";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";

interface RoleRow {
  id: number;
  code: string;
  name: string;
  description: string;
  hierarchy_level: number;
  permissions: string[];
}

interface PermRow {
  id: number;
  code: string;
  name: string;
  module: string;
}

export function RolesPage() {
  const [editingRole, setEditingRole] = useState<RoleRow | null>(null);
  const [selectedPerms, setSelectedPerms] = useState<string[]>([]);
  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data: roles, isLoading } = useQuery({
    queryKey: ["rbac-roles"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<RoleRow>>("/rbac/roles/?page_size=20")).data.results,
  });

  const { data: allPerms } = useQuery({
    queryKey: ["rbac-permissions"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<PermRow>>("/rbac/permissions/?page_size=100")).data.results,
  });

  const saveMutation = useMutation({
    mutationFn: () =>
      apiClient.post(`/rbac/roles/${editingRole?.id}/set-permissions/`, {
        permission_codes: selectedPerms,
      }),
    onSuccess: () => {
      addToast("success", "Role permissions updated.");
      setEditingRole(null);
      qc.invalidateQueries({ queryKey: ["rbac-roles"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const togglePerm = (code: string) => {
    setSelectedPerms((prev) =>
      prev.includes(code) ? prev.filter((p) => p !== code) : [...prev, code]
    );
  };

  if (isLoading) return <LoadingSpinner />;

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-xl font-bold text-slate-900">Role & Permission Management</h1>
        <p className="text-xs text-slate-500">Configure RBAC roles and granular API permissions.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {roles?.map((r) => (
          <div key={r.id} className="bg-white border border-slate-200 rounded p-4 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-bold text-slate-900">{r.name}</h2>
                <span className="text-[11px] font-mono px-2 py-0.5 bg-slate-100 rounded">{r.code}</span>
              </div>
              <p className="text-xs text-slate-500 mt-1">{r.description}</p>
              <div className="flex flex-wrap gap-1 mt-3">
                {r.permissions.map((p) => (
                  <span key={p} className="px-1.5 py-0.5 text-[10px] bg-slate-100 border border-slate-200 rounded font-mono">
                    {p}
                  </span>
                ))}
              </div>
            </div>
            <div className="mt-4 pt-3 border-t border-slate-100 flex justify-end">
              <button
                type="button"
                onClick={() => {
                  setEditingRole(r);
                  setSelectedPerms(r.permissions);
                }}
                className="inline-flex items-center gap-1 px-2.5 py-1 text-xs border border-slate-300 rounded hover:bg-slate-50"
              >
                <ShieldCheck className="w-3.5 h-3.5" /> Configure Permissions
              </button>
            </div>
          </div>
        ))}
      </div>

      <Modal open={Boolean(editingRole)} title={`Configure Permissions: ${editingRole?.name}`} onClose={() => setEditingRole(null)}>
        <div className="space-y-3">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 max-h-72 overflow-y-auto">
            {allPerms?.map((p) => (
              <label key={p.id} className="flex items-center gap-2 text-xs p-2 border border-slate-200 rounded cursor-pointer hover:bg-slate-50">
                <input
                  type="checkbox"
                  checked={selectedPerms.includes(p.code)}
                  onChange={() => togglePerm(p.code)}
                />
                <span>
                  <div className="font-medium text-slate-800">{p.name}</div>
                  <div className="text-[10px] font-mono text-slate-500">{p.code}</div>
                </span>
              </label>
            ))}
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setEditingRole(null)} className="px-3.5 py-1.5 text-sm border border-slate-300 rounded">Cancel</button>
            <button type="button" onClick={() => saveMutation.mutate()} className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Save Permissions</button>
          </div>
        </div>
      </Modal>
    </div>
  );
}

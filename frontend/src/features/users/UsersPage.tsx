import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, UserCheck, UserX } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse, User } from "../../types";

export function UsersPage() {
  const [page, setPage] = useState(1);
  const [open, setOpen] = useState(false);
  const [email, setEmail] = useState("");
  const [username, setUsername] = useState("");
  const [fullName, setFullName] = useState("");
  const [roleCode, setRoleCode] = useState("SHOP_DEALER");
  const [password, setPassword] = useState("Demo@12345");

  const { addToast } = useToastStore();
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["users", page],
    queryFn: async () => (await apiClient.get<PaginatedResponse<User>>(`/accounts/users/?page=${page}`)).data,
  });

  const createMutation = useMutation({
    mutationFn: () =>
      apiClient.post("/accounts/users/", {
        email,
        username,
        full_name: fullName,
        role_code: roleCode,
        password,
      }),
    onSuccess: () => {
      addToast("success", "User account created.");
      setOpen(false);
      setEmail("");
      setUsername("");
      setFullName("");
      qc.invalidateQueries({ queryKey: ["users"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const toggleMutation = useMutation({
    mutationFn: ({ id, active }: { id: number; active: boolean }) =>
      apiClient.post(`/accounts/users/${id}/${active ? "deactivate" : "activate"}/`),
    onSuccess: () => {
      addToast("success", "User status updated.");
      qc.invalidateQueries({ queryKey: ["users"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">User Management</h1>
          <p className="text-xs text-slate-500">Create, activate, deactivate, and manage system user accounts.</p>
        </div>
        <button
          type="button"
          onClick={() => setOpen(true)}
          className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
        >
          <Plus className="w-4 h-4" /> Create User
        </button>
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : (
        <div className="bg-white border border-slate-200 rounded overflow-hidden">
          <table className="w-full text-left border-collapse text-sm">
            <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-600">
              <tr>
                <th className="py-2.5 px-4">Name</th>
                <th className="py-2.5 px-4">Email</th>
                <th className="py-2.5 px-4">Role</th>
                <th className="py-2.5 px-4">Scope</th>
                <th className="py-2.5 px-4">Status</th>
                <th className="py-2.5 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {data?.results.map((u) => (
                <tr key={u.id} className="hover:bg-slate-50">
                  <td className="py-2.5 px-4 font-medium">{u.full_name}</td>
                  <td className="py-2.5 px-4 text-xs">{u.email}</td>
                  <td className="py-2.5 px-4 text-xs font-mono">{u.role_code}</td>
                  <td className="py-2.5 px-4 text-xs">{u.district_name || u.state_name || "All"}</td>
                  <td className="py-2.5 px-4"><StatusBadge status={u.is_active ? "ACTIVE" : "INACTIVE"} /></td>
                  <td className="py-2.5 px-4 text-right">
                    <button
                      type="button"
                      onClick={() => toggleMutation.mutate({ id: u.id, active: u.is_active })}
                      className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-slate-300 rounded hover:bg-slate-100"
                    >
                      {u.is_active ? <><UserX className="w-3 h-3" /> Deactivate</> : <><UserCheck className="w-3 h-3" /> Activate</>}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {data && <Pagination page={data.page} totalPages={data.total_pages} totalCount={data.count} onPageChange={setPage} />}
        </div>
      )}

      <Modal open={open} title="Create System User" onClose={() => setOpen(false)}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Full Name *</label>
            <input required value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Email *</label>
              <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Username *</label>
              <input required value={username} onChange={(e) => setUsername(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Role *</label>
              <select value={roleCode} onChange={(e) => setRoleCode(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white">
                <option value="STATE_ADMIN">State Administrator</option>
                <option value="DISTRICT_OFFICER">District Supply Officer</option>
                <option value="MANDAL_OFFICER">Mandal Supply Officer</option>
                <option value="WAREHOUSE_MANAGER">Warehouse Manager</option>
                <option value="SHOP_DEALER">Fair Price Shop Dealer</option>
                <option value="PDS_INSPECTOR">PDS Inspector</option>
                <option value="BENEFICIARY">Beneficiary</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Initial Password *</label>
              <input type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-2">
            <button type="button" onClick={() => setOpen(false)} className="px-3.5 py-1.5 text-sm border border-slate-300 rounded">Cancel</button>
            <button type="submit" disabled={createMutation.isPending} className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Create</button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

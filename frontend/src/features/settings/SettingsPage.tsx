import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { apiClient, extractErrorMessage } from "../../api/client";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import { formatDateTime } from "../../utils/formatters";

export function SettingsPage() {
  const { user, refreshProfile } = useAuthStore();
  const { addToast } = useToastStore();
  const [fullName, setFullName] = useState(user?.full_name || "");
  const [phone, setPhone] = useState(user?.phone || "");
  const [oldPassword, setOldPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");

  const { data: loginHistory } = useQuery({
    queryKey: ["login-history"],
    queryFn: async () => (await apiClient.get<{ id: number; email: string; ip_address: string; succeeded: boolean; created_at: string }[]>("/auth/login-history/")).data,
  });

  const profileMutation = useMutation({
    mutationFn: () => apiClient.patch("/accounts/users/me/update/", { full_name: fullName, phone }),
    onSuccess: async () => {
      await refreshProfile();
      addToast("success", "Profile updated.");
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const passwordMutation = useMutation({
    mutationFn: () => apiClient.post("/auth/change-password/", { old_password: oldPassword, new_password: newPassword }),
    onSuccess: () => {
      addToast("success", "Password changed successfully.");
      setOldPassword("");
      setNewPassword("");
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-xl font-bold text-slate-900">Account & Security Settings</h1>
        <p className="text-xs text-slate-500">Update your profile, change password, and review recent login activity.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            profileMutation.mutate();
          }}
          className="bg-white border border-slate-200 rounded p-4 space-y-3"
        >
          <h2 className="text-sm font-semibold text-slate-900">Profile Information</h2>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Full Name</label>
            <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Phone</label>
            <input value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <button type="submit" className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Save Profile</button>
        </form>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            passwordMutation.mutate();
          }}
          className="bg-white border border-slate-200 rounded p-4 space-y-3"
        >
          <h2 className="text-sm font-semibold text-slate-900">Change Password</h2>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Current Password</label>
            <input type="password" required value={oldPassword} onChange={(e) => setOldPassword(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">New Password</label>
            <input type="password" required minLength={8} value={newPassword} onChange={(e) => setNewPassword(e.target.value)} className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded" />
          </div>
          <button type="submit" className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded">Update Password</button>
        </form>
      </div>

      <div className="bg-white border border-slate-200 rounded overflow-hidden">
        <div className="px-4 py-3 bg-slate-50 border-b border-slate-200 text-xs font-semibold uppercase text-slate-600">
          Recent Login History
        </div>
        <table className="w-full text-left border-collapse text-xs">
          <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
            <tr>
              <th className="py-2 px-4">Date</th>
              <th className="py-2 px-4">IP Address</th>
              <th className="py-2 px-4">Outcome</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {loginHistory?.map((h) => (
              <tr key={h.id}>
                <td className="py-2 px-4">{formatDateTime(h.created_at)}</td>
                <td className="py-2 px-4">{h.ip_address || "127.0.0.1"}</td>
                <td className="py-2 px-4">{h.succeeded ? "Success" : "Failed"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Plus, Search, UserX } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { EmptyState } from "../../components/common/EmptyState";
import { ErrorBanner } from "../../components/common/ErrorBanner";
import { LoadingSpinner } from "../../components/common/LoadingSpinner";
import { Pagination } from "../../components/common/Pagination";
import { StatusBadge } from "../../components/common/StatusBadge";
import { Modal } from "../../components/dialogs/Modal";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { PaginatedResponse } from "../../types";

interface BeneficiaryRow {
  id: number;
  beneficiary_code: string;
  full_name: string;
  phone: string;
  aadhaar_masked: string;
  approval_status: string;
  shop_code?: string;
  shop_name?: string;
  district_name?: string;
  mandal_name?: string;
  member_count: number;
  ration_card_number?: string;
  ration_card_category?: string;
}

export function BeneficiariesPage() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [createOpen, setCreateOpen] = useState(false);

  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [aadhaar, setAadhaar] = useState("");
  const [address, setAddress] = useState("");
  const [shopId, setShopId] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [cardNumber, setCardNumber] = useState("");

  const { hasRole } = useAuthStore();
  const { addToast } = useToastStore();
  const queryClient = useQueryClient();

  const { data, isLoading, isError } = useQuery({
    queryKey: ["beneficiaries", page, search, statusFilter],
    queryFn: async () => {
      const params = new URLSearchParams({ page: String(page) });
      if (search) params.set("search", search);
      if (statusFilter) params.set("approval_status", statusFilter);
      const res = await apiClient.get<PaginatedResponse<BeneficiaryRow>>(`/beneficiaries/records/?${params}`);
      return res.data;
    },
  });

  const { data: shops } = useQuery({
    queryKey: ["shops-lookup"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<{ id: number; shop_code: string; name: string; state: number; district: number; mandal: number; village: number }>>("/shops/shops/?page_size=100")).data.results,
  });

  const { data: categories } = useQuery({
    queryKey: ["card-categories-lookup"],
    queryFn: async () => (await apiClient.get<PaginatedResponse<{ id: number; code: string; name: string }>>("/ration-cards/categories/?page_size=50")).data.results,
  });

  const approveMutation = useMutation({
    mutationFn: (id: number) => apiClient.post(`/beneficiaries/records/${id}/approve/`),
    onSuccess: () => {
      addToast("success", "Beneficiary approved successfully.");
      queryClient.invalidateQueries({ queryKey: ["beneficiaries"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const deactivateMutation = useMutation({
    mutationFn: (id: number) => apiClient.post(`/beneficiaries/records/${id}/deactivate/`),
    onSuccess: () => {
      addToast("info", "Beneficiary deactivated.");
      queryClient.invalidateQueries({ queryKey: ["beneficiaries"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const createMutation = useMutation({
    mutationFn: async () => {
      const selectedShop = shops?.find((s) => s.id === Number(shopId)) || shops?.[0];
      if (!selectedShop) throw new Error("Select a Fair Price Shop.");
      const hhRes = await apiClient.post<{ id: number }>("/households/households/", {
        household_code: `HH-${Date.now().toString().slice(-6)}`,
        head_name: fullName,
        address_line: address || "Main Street",
        state: selectedShop.state,
        district: selectedShop.district,
        mandal: selectedShop.mandal,
        village: selectedShop.village,
      });
      await apiClient.post("/households/members/", {
        household: hhRes.data.id,
        full_name: fullName,
        relationship: "HEAD",
        gender: "O",
        age: 35,
        aadhaar_input: aadhaar,
        is_verified: true,
      });
      if (categoryId && cardNumber) {
        await apiClient.post("/ration-cards/cards/", {
          card_number: cardNumber,
          household: hhRes.data.id,
          category: Number(categoryId),
        });
      }
      return apiClient.post("/beneficiaries/records/", {
        household: hhRes.data.id,
        assigned_shop: selectedShop.id,
        full_name: fullName,
        phone,
        aadhaar_input: aadhaar,
        aadhaar_verified: Boolean(aadhaar),
        state: selectedShop.state,
        district: selectedShop.district,
        mandal: selectedShop.mandal,
        village: selectedShop.village,
      });
    },
    onSuccess: () => {
      addToast("success", "Beneficiary & household registered.");
      setCreateOpen(false);
      setFullName("");
      setPhone("");
      setAadhaar("");
      setAddress("");
      setCardNumber("");
      queryClient.invalidateQueries({ queryKey: ["beneficiaries"] });
    },
    onError: (err) => addToast("error", extractErrorMessage(err)),
  });

  const canManage = hasRole("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER");

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Beneficiaries</h1>
          <p className="text-xs text-slate-500">Manage registered PDS beneficiaries, households, and approvals.</p>
        </div>
        {canManage && (
          <button
            type="button"
            onClick={() => setCreateOpen(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded"
          >
            <Plus className="w-4 h-4" /> Register Beneficiary
          </button>
        )}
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
            placeholder="Search by beneficiary code, name, or phone..."
            className="w-full pl-9 pr-3 py-1.5 text-sm border border-slate-300 rounded"
          />
        </div>
        <select
          value={statusFilter}
          onChange={(e) => {
            setStatusFilter(e.target.value);
            setPage(1);
          }}
          className="px-3 py-1.5 text-sm border border-slate-300 rounded bg-white"
        >
          <option value="">All Approval Statuses</option>
          <option value="PENDING">Pending</option>
          <option value="APPROVED">Approved</option>
          <option value="DEACTIVATED">Deactivated</option>
        </select>
      </div>

      {isLoading ? (
        <LoadingSpinner />
      ) : isError ? (
        <ErrorBanner message="Failed to load beneficiaries." />
      ) : !data?.results.length ? (
        <EmptyState />
      ) : (
        <div className="bg-white border border-slate-200 rounded overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-600">
                <tr>
                  <th className="py-2.5 px-4">Code</th>
                  <th className="py-2.5 px-4">Beneficiary</th>
                  <th className="py-2.5 px-4">Ration Card</th>
                  <th className="py-2.5 px-4">Members</th>
                  <th className="py-2.5 px-4">Assigned Shop</th>
                  <th className="py-2.5 px-4">Aadhaar (Masked)</th>
                  <th className="py-2.5 px-4">Status</th>
                  {canManage && <th className="py-2.5 px-4 text-right">Actions</th>}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {data.results.map((b) => (
                  <tr key={b.id} className="hover:bg-slate-50">
                    <td className="py-2.5 px-4 font-mono text-xs">{b.beneficiary_code}</td>
                    <td className="py-2.5 px-4">
                      <div className="font-medium text-slate-900">{b.full_name}</div>
                      <div className="text-xs text-slate-500">{b.phone}</div>
                    </td>
                    <td className="py-2.5 px-4">
                      <div>{b.ration_card_number || "—"}</div>
                      <div className="text-xs text-slate-500">{b.ration_card_category || ""}</div>
                    </td>
                    <td className="py-2.5 px-4">{b.member_count}</td>
                    <td className="py-2.5 px-4 text-xs">{b.shop_code || "Unassigned"}</td>
                    <td className="py-2.5 px-4 font-mono text-xs">{b.aadhaar_masked}</td>
                    <td className="py-2.5 px-4">
                      <StatusBadge status={b.approval_status} />
                    </td>
                    {canManage && (
                      <td className="py-2.5 px-4 text-right space-x-1.5 whitespace-nowrap">
                        {b.approval_status === "PENDING" && (
                          <button
                            type="button"
                            onClick={() => approveMutation.mutate(b.id)}
                            className="inline-flex items-center gap-1 px-2 py-1 text-xs bg-emerald-700 text-white rounded hover:bg-emerald-800"
                          >
                            <Check className="w-3 h-3" /> Approve
                          </button>
                        )}
                        {b.approval_status !== "DEACTIVATED" && (
                          <button
                            type="button"
                            onClick={() => deactivateMutation.mutate(b.id)}
                            className="inline-flex items-center gap-1 px-2 py-1 text-xs border border-slate-300 text-slate-700 rounded hover:bg-slate-100"
                          >
                            <UserX className="w-3 h-3" /> Deactivate
                          </button>
                        )}
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pagination
            page={data.page}
            totalPages={data.total_pages}
            totalCount={data.count}
            onPageChange={setPage}
          />
        </div>
      )}

      <Modal open={createOpen} title="Register Beneficiary & Household" onClose={() => setCreateOpen(false)}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-3"
        >
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Full Name *</label>
            <input
              required
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Phone</label>
              <input
                value={phone}
                onChange={(e) => setPhone(e.target.value)}
                className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Aadhaar (Synthetic 12-digit)</label>
              <input
                value={aadhaar}
                onChange={(e) => setAadhaar(e.target.value)}
                placeholder="999900001234"
                className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded"
              />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Address *</label>
            <input
              required
              value={address}
              onChange={(e) => setAddress(e.target.value)}
              className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-700 mb-1">Fair Price Shop *</label>
            <select
              required
              value={shopId}
              onChange={(e) => setShopId(e.target.value)}
              className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white"
            >
              <option value="">Select shop...</option>
              {shops?.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.shop_code} - {s.name}
                </option>
              ))}
            </select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Ration Card Category</label>
              <select
                value={categoryId}
                onChange={(e) => setCategoryId(e.target.value)}
                className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded bg-white"
              >
                <option value="">Optional...</option>
                {categories?.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.code} - {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Ration Card Number</label>
              <input
                value={cardNumber}
                onChange={(e) => setCardNumber(e.target.value)}
                placeholder="TS-HYD-2026-000201"
                className="w-full px-3 py-1.5 text-sm border border-slate-300 rounded"
              />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-3">
            <button
              type="button"
              onClick={() => setCreateOpen(false)}
              className="px-3.5 py-1.5 text-sm border border-slate-300 rounded"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={createMutation.isPending}
              className="px-3.5 py-1.5 text-sm bg-gov-navy text-white rounded hover:bg-gov-slate"
            >
              {createMutation.isPending ? "Saving..." : "Register"}
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

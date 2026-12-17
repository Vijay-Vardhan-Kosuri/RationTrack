import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useNavigate } from "react-router-dom";
import { Shield } from "lucide-react";
import { apiClient, extractErrorMessage } from "../../api/client";
import { useAuthStore } from "../../store/authStore";
import { useToastStore } from "../../store/toastStore";
import type { User } from "../../types";

const loginSchema = z.object({
  email: z.string().email("Enter a valid official email address"),
  password: z.string().min(6, "Password must be at least 6 characters"),
});

type LoginFormValues = z.infer<typeof loginSchema>;

const DEMO_ACCOUNTS = [
  { label: "Super Admin", email: "superadmin@rationtrack.gov.in" },
  { label: "State Admin", email: "stateadmin@rationtrack.gov.in" },
  { label: "District Officer", email: "dso.hyd@rationtrack.gov.in" },
  { label: "Mandal Officer", email: "mso.amberpet@rationtrack.gov.in" },
  { label: "Warehouse Mgr", email: "warehouse.hyd@rationtrack.gov.in" },
  { label: "FPS Dealer", email: "dealer.fps101@rationtrack.gov.in" },
  { label: "PDS Inspector", email: "inspector.hyd@rationtrack.gov.in" },
  { label: "Beneficiary", email: "beneficiary1@rationtrack.gov.in" },
];

export function LoginPage() {
  const [errorMsg, setErrorMsg] = useState("");
  const { setSession } = useAuthStore();
  const { addToast } = useToastStore();
  const navigate = useNavigate();

  const {
    register,
    handleSubmit,
    setValue,
    formState: { errors, isSubmitting },
  } = useForm<LoginFormValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });

  const onSubmit = async (values: LoginFormValues) => {
    setErrorMsg("");
    try {
      const res = await apiClient.post<{ access: string; refresh: string; user: User }>(
        "/auth/login/",
        values
      );
      setSession(res.data.access, res.data.refresh, res.data.user);
      addToast("success", `Signed in as ${res.data.user.full_name}`);
      navigate("/dashboard");
    } catch (err) {
      setErrorMsg(extractErrorMessage(err));
    }
  };

  const fillDemo = (email: string) => {
    setValue("email", email);
    setValue("password", "Demo@12345");
  };

  return (
    <div className="min-h-screen bg-slate-100 flex flex-col justify-center py-10 px-4">
      <div className="max-w-md w-full mx-auto bg-white border border-slate-200 rounded shadow-sm p-6 sm:p-8">
        <div className="flex items-center gap-3 pb-5 border-b border-slate-200">
          <div className="w-10 h-10 rounded bg-gov-navy flex items-center justify-center">
            <Shield className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-lg font-bold text-slate-900">RationTrack PDS</h1>
            <p className="text-xs text-slate-500">Public Distribution Management System</p>
          </div>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
          {errorMsg && (
            <div className="p-2.5 text-xs text-rose-800 bg-rose-50 border border-rose-200 rounded">
              {errorMsg}
            </div>
          )}

          <div>
            <label htmlFor="email" className="block text-xs font-medium text-slate-700 mb-1">
              Email Address
            </label>
            <input
              id="email"
              type="email"
              {...register("email")}
              placeholder="officer@rationtrack.gov.in"
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded focus:outline-none focus:ring-2 focus:ring-gov-slate"
            />
            {errors.email && <p className="text-xs text-rose-600 mt-1">{errors.email.message}</p>}
          </div>

          <div>
            <label htmlFor="password" className="block text-xs font-medium text-slate-700 mb-1">
              Password
            </label>
            <input
              id="password"
              type="password"
              {...register("password")}
              placeholder="••••••••"
              className="w-full px-3 py-2 text-sm border border-slate-300 rounded focus:outline-none focus:ring-2 focus:ring-gov-slate"
            />
            {errors.password && (
              <p className="text-xs text-rose-600 mt-1">{errors.password.message}</p>
            )}
          </div>

          <button
            type="submit"
            disabled={isSubmitting}
            className="w-full py-2 px-4 text-sm font-medium text-white bg-gov-navy hover:bg-gov-slate rounded disabled:opacity-50"
          >
            {isSubmitting ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div className="mt-6 pt-5 border-t border-slate-200">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500 mb-2">
            Development Demo Accounts (Password: Demo@12345)
          </p>
          <div className="grid grid-cols-2 gap-1.5">
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                onClick={() => fillDemo(acc.email)}
                className="text-left px-2.5 py-1.5 text-xs border border-slate-200 rounded hover:bg-slate-50 text-slate-700"
              >
                {acc.label}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

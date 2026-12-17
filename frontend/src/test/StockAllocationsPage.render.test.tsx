import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import { StockAllocationsPage } from "../features/stock/StockAllocationsPage";
import { useAuthStore } from "../store/authStore";

vi.mock("../api/client", () => ({
  apiClient: {
    get: vi.fn().mockResolvedValue({ data: { count: 0, page: 1, total_pages: 1, results: [], kpis: {}, charts: { warehouse_stock_by_commodity: [], distribution_by_commodity: [], grievances_by_status: [] }, current_month: "2026-12" } }),
    post: vi.fn().mockResolvedValue({ data: {} }),
    patch: vi.fn().mockResolvedValue({ data: {} }),
  },
  extractErrorMessage: (e: unknown) => String(e),
}));

describe("StockAllocationsPage", () => {
  it("mounts cleanly for authenticated Super Admin", () => {
    useAuthStore.getState().setSession("t", "r", {
      id: 1, email: "su@test.gov", username: "su", full_name: "SU", phone: "",
      employee_id: "", role_code: "SUPER_ADMIN", state: 1, district: null, mandal: null,
      is_active: true, last_login: null, created_at: "", permissions: ["*"],
    });
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    const { container } = render(
      <QueryClientProvider client={qc}>
        <MemoryRouter><StockAllocationsPage /></MemoryRouter>
      </QueryClientProvider>
    );
    expect(container).toBeTruthy();
  });
});

import { describe, expect, it } from "vitest";
import { NAV_ITEMS } from "../constants/navigation";
import { useAuthStore } from "../store/authStore";

describe("Navigation RBAC for WAREHOUSE_MANAGER", () => {
  it("filters navigation items accurately for WAREHOUSE_MANAGER", () => {
    useAuthStore.getState().setSession("t", "r", {
      id: 1, email: "u@test.gov", username: "u", full_name: "U", phone: "",
      employee_id: "", role_code: "WAREHOUSE_MANAGER", state: 1, district: 1, mandal: 1,
      is_active: true, last_login: null, created_at: "", permissions: [],
    });
    const visible = NAV_ITEMS.filter((n) => !n.roles || useAuthStore.getState().hasRole(...n.roles));
    expect(visible.length).toBeGreaterThan(0);
    expect(visible.some((n) => n.path === "/dashboard")).toBe(true);
  });
});

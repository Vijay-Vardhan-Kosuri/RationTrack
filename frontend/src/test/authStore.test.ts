import { describe, expect, it } from "vitest";
import { useAuthStore } from "../store/authStore";

describe("authStore", () => {
  it("checks roles and permissions", () => {
    useAuthStore.getState().setSession("acc", "ref", {
      id: 1, email: "dealer@test.gov", username: "dealer", full_name: "Dealer",
      phone: "", employee_id: "", role_code: "SHOP_DEALER", state: 1, district: 1, mandal: 1,
      is_active: true, last_login: null, created_at: "", permissions: ["distributions.create"],
    });
    expect(useAuthStore.getState().hasRole("SHOP_DEALER")).toBe(true);
    expect(useAuthStore.getState().hasRole("SUPER_ADMIN")).toBe(false);
    expect(useAuthStore.getState().hasPermission("distributions.create")).toBe(true);
  });
});

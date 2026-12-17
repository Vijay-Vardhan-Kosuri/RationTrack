import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { describe, expect, it } from "vitest";
import { ProtectedRoute } from "../components/layout/ProtectedRoute";
import { useAuthStore } from "../store/authStore";

describe("ProtectedRoute", () => {
  it("blocks unauthorized role", () => {
    useAuthStore.getState().setSession("acc", "ref", {
      id: 2, email: "ben@test.gov", username: "ben", full_name: "Ben",
      phone: "", employee_id: "", role_code: "BENEFICIARY", state: 1, district: 1, mandal: 1,
      is_active: true, last_login: null, created_at: "", permissions: [],
    });
    render(
      <MemoryRouter initialEntries={["/roles"]}>
        <Routes>
          <Route element={<ProtectedRoute allowedRoles={["SUPER_ADMIN"]} />}>
            <Route path="/roles" element={<div>Secret Roles</div>} />
          </Route>
        </Routes>
      </MemoryRouter>
    );
    expect(screen.getByText("Access Restricted")).toBeInTheDocument();
  });
});

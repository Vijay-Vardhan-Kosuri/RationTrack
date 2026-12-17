import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { ToastContainer } from "./components/common/ToastContainer";
import { AppLayout } from "./components/layout/AppLayout";
import { ProtectedRoute } from "./components/layout/ProtectedRoute";
import { AuditLogsPage } from "./features/audit/AuditLogsPage";
import { LoginPage } from "./features/authentication/LoginPage";
import { BeneficiariesPage } from "./features/beneficiaries/BeneficiariesPage";
import { CommoditiesPage } from "./features/commodities/CommoditiesPage";
import { DashboardPage } from "./features/dashboard/DashboardPage";
import { DistributionsPage } from "./features/distributions/DistributionsPage";
import { EntitlementsPage } from "./features/entitlements/EntitlementsPage";
import { GrievancesPage } from "./features/grievances/GrievancesPage";
import { InspectionsPage } from "./features/inspections/InspectionsPage";
import { NotificationsPage } from "./features/notifications/NotificationsPage";
import { RationCardsPage } from "./features/ration-cards/RationCardsPage";
import { ShopsPage } from "./features/ration-shops/ShopsPage";
import { ReportsPage } from "./features/reports/ReportsPage";
import { RolesPage } from "./features/roles/RolesPage";
import { SettingsPage } from "./features/settings/SettingsPage";
import { StockAllocationsPage } from "./features/stock/StockAllocationsPage";
import { TransactionsPage } from "./features/transactions/TransactionsPage";
import { UsersPage } from "./features/users/UsersPage";
import { WarehousesPage } from "./features/warehouses/WarehousesPage";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route element={<ProtectedRoute />}>
            <Route element={<AppLayout />}>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route
                element={
                  <ProtectedRoute
                    allowedRoles={[
                      "SUPER_ADMIN",
                      "STATE_ADMIN",
                      "DISTRICT_OFFICER",
                      "MANDAL_OFFICER",
                      "SHOP_DEALER",
                      "PDS_INSPECTOR",
                    ]}
                  />
                }
              >
                <Route path="/beneficiaries" element={<BeneficiariesPage />} />
              </Route>
              <Route path="/ration-cards" element={<RationCardsPage />} />
              <Route path="/commodities" element={<CommoditiesPage />} />
              <Route path="/warehouses" element={<WarehousesPage />} />
              <Route path="/shops" element={<ShopsPage />} />
              <Route path="/stock" element={<StockAllocationsPage />} />
              <Route path="/entitlements" element={<EntitlementsPage />} />
              <Route path="/distributions" element={<DistributionsPage />} />
              <Route path="/transactions" element={<TransactionsPage />} />
              <Route path="/grievances" element={<GrievancesPage />} />
              <Route path="/inspections" element={<InspectionsPage />} />
              <Route path="/reports" element={<ReportsPage />} />
              <Route path="/notifications" element={<NotificationsPage />} />
              <Route
                element={
                  <ProtectedRoute allowedRoles={["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER"]} />
                }
              >
                <Route path="/users" element={<UsersPage />} />
                <Route path="/audit" element={<AuditLogsPage />} />
              </Route>
              <Route element={<ProtectedRoute allowedRoles={["SUPER_ADMIN"]} />}>
                <Route path="/roles" element={<RolesPage />} />
              </Route>
              <Route path="/settings" element={<SettingsPage />} />
            </Route>
          </Route>
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
        <ToastContainer />
      </BrowserRouter>
    </QueryClientProvider>
  );
}

export default App;

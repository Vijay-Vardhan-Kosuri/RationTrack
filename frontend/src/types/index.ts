export type RoleCode =
  | "SUPER_ADMIN"
  | "STATE_ADMIN"
  | "DISTRICT_OFFICER"
  | "MANDAL_OFFICER"
  | "WAREHOUSE_MANAGER"
  | "SHOP_DEALER"
  | "PDS_INSPECTOR"
  | "BENEFICIARY";

export interface User {
  id: number;
  email: string;
  username: string;
  full_name: string;
  phone: string;
  employee_id: string;
  role_code: RoleCode;
  state: number | null;
  state_name?: string;
  district: number | null;
  district_name?: string;
  mandal: number | null;
  mandal_name?: string;
  is_active: boolean;
  last_login: string | null;
  created_at: string;
  permissions: string[];
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  page: number;
  page_size: number;
  total_pages: number;
  results: T[];
}

export interface DashboardData {
  role: RoleCode;
  current_month: string;
  kpis: Record<string, number>;
  charts: {
    warehouse_stock_by_commodity: { commodity: string; unit: string; quantity: number }[];
    distribution_by_commodity: { commodity: string; unit: string; quantity: number }[];
    grievances_by_status: { status: string; count: number }[];
  };
}

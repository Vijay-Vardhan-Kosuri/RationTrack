import type { RoleCode } from "../types";

export interface NavItem {
  label: string;
  path: string;
  icon: string;
  roles?: RoleCode[];
}

export const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", path: "/dashboard", icon: "LayoutDashboard" },
  {
    label: "Beneficiaries",
    path: "/beneficiaries",
    icon: "Users",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "SHOP_DEALER", "PDS_INSPECTOR"],
  },
  { label: "Ration Cards", path: "/ration-cards", icon: "CreditCard" },
  {
    label: "Commodities",
    path: "/commodities",
    icon: "Package",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "WAREHOUSE_MANAGER", "SHOP_DEALER"],
  },
  {
    label: "Warehouses",
    path: "/warehouses",
    icon: "Warehouse",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "WAREHOUSE_MANAGER"],
  },
  {
    label: "Fair Price Shops",
    path: "/shops",
    icon: "Store",
  },
  {
    label: "Stock & Allocations",
    path: "/stock",
    icon: "ArrowLeftRight",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "WAREHOUSE_MANAGER", "SHOP_DEALER"],
  },
  { label: "Monthly Entitlements", path: "/entitlements", icon: "CalendarCheck" },
  {
    label: "Ration Distribution",
    path: "/distributions",
    icon: "ShoppingBag",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "SHOP_DEALER", "BENEFICIARY"],
  },
  { label: "Transactions", path: "/transactions", icon: "Receipt" },
  { label: "Grievances", path: "/grievances", icon: "MessageSquareWarning" },
  {
    label: "Inspections",
    path: "/inspections",
    icon: "ClipboardCheck",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "PDS_INSPECTOR", "SHOP_DEALER"],
  },
  {
    label: "Reports",
    path: "/reports",
    icon: "BarChart3",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER", "WAREHOUSE_MANAGER", "SHOP_DEALER", "PDS_INSPECTOR"],
  },
  { label: "Notifications", path: "/notifications", icon: "Bell" },
  {
    label: "User Management",
    path: "/users",
    icon: "UserCog",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER"],
  },
  {
    label: "Role Management",
    path: "/roles",
    icon: "ShieldCheck",
    roles: ["SUPER_ADMIN"],
  },
  {
    label: "Audit Logs",
    path: "/audit",
    icon: "FileClock",
    roles: ["SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER"],
  },
  { label: "Settings", path: "/settings", icon: "Settings" },
];

# Test Inventory

RationTrack includes **141 automated test files** (86 backend `pytest` files + 55 frontend `Vitest` files):
- `backend/tests/unit/` (25 files): Utils, models, Aadhaar masking, soft delete, RBAC seeding, entitlement math, inventory constraints, audit/notification/transaction services.
- `backend/tests/api/` (36 files): Auth, accounts, RBAC, locations, households, beneficiaries, ration cards, commodities, warehouses, shops, inventory, allocations, entitlements, distributions, transactions, grievances, inspections, notifications, reports, audit, OpenAPI, health checks.
- `backend/tests/security/` (15 files): Unauthenticated rejection, cross-district isolation, cross-shop isolation, beneficiary isolation, role escalation prevention, Aadhaar masking, negative stock & duplicate prevention.
- `backend/tests/integration/` (10 files): End-to-end Acceptance Scenarios 1–7, partial distribution, concurrent stock safety, notification triggers.
- `frontend/src/test/` (55 files): Reusable UI components, stores, formatters, RBAC navigation for all 8 roles, ProtectedRoute, LoginPage, and all 18 feature pages.

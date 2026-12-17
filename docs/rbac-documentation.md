# RBAC Matrix & Data Isolation

RationTrack enforces both permission-based API authorization (`HasRoleOrPermission`) and organizational scope filtering (`scope_queryset_for_user`) on the backend.

| Role | Scope | Key Capabilities |
|---|---|---|
| `SUPER_ADMIN` | System-wide | Full access, user/role/permission management, system config, audit logs |
| `STATE_ADMIN` | Assigned State | State PDS ops, district admins, commodities, state reports |
| `DISTRICT_OFFICER` | Assigned District | District ops, approve stock allocations, generate entitlements, resolve grievances |
| `MANDAL_OFFICER` | Assigned Mandal | Verify/approve beneficiaries, monitor village shops, resolve local grievances |
| `WAREHOUSE_MANAGER` | Assigned Warehouse | Record incoming stock, dispatch approved allocations |
| `SHOP_DEALER` | Assigned Shop | View shop beneficiaries & stock, request stock, record distributions |
| `PDS_INSPECTOR` | Assigned Area/Shops | Conduct shop inspections, verify stock/records, submit compliance reports |
| `BENEFICIARY` | Personal Record | View personal ration card, monthly entitlement, distribution history, submit grievances |

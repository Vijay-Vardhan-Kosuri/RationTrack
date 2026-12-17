# API Documentation

Interactive OpenAPI / Swagger documentation is served at `/api/docs/` and ReDoc at `/api/redoc/`.

| Group | Base Path | Key Endpoints |
|---|---|---|
| Auth | `/api/v1/auth/` | `login/`, `logout/`, `refresh/`, `change-password/`, `password-reset/`, `login-history/` |
| Accounts | `/api/v1/accounts/` | `users/`, `users/me/`, `users/{id}/activate/`, `users/{id}/deactivate/` |
| RBAC | `/api/v1/rbac/` | `roles/`, `roles/{id}/set-permissions/`, `permissions/`, `user-roles/` |
| Locations | `/api/v1/locations/` | `states/`, `districts/`, `mandals/`, `villages/`, `configurations/` |
| Households | `/api/v1/households/` | `households/`, `members/` |
| Beneficiaries | `/api/v1/beneficiaries/` | `records/`, `records/{id}/approve/`, `records/{id}/deactivate/`, `records/{id}/transfer-shop/` |
| Ration Cards | `/api/v1/ration-cards/` | `categories/`, `cards/`, `cards/{id}/approve/`, `cards/{id}/renew/`, `cards/{id}/digital-card/` |
| Commodities | `/api/v1/commodities/` | `items/`, `pricing/`, `batches/` |
| Warehouses | `/api/v1/warehouses/` | `warehouses/` |
| Fair Price Shops | `/api/v1/shops/` | `shops/` |
| Inventory | `/api/v1/inventory/` | `warehouse-stock/`, `warehouse-stock/record-incoming/`, `shop-stock/`, `movements/` |
| Allocations | `/api/v1/allocations/` | `requests/`, `requests/{id}/approve/`, `dispatch/`, `confirm-receipt/`, `reject/`, `cancel/` |
| Entitlements | `/api/v1/entitlements/` | `schemes/`, `rules/`, `monthly/`, `monthly/generate/` |
| Distributions | `/api/v1/distributions/` | `records/`, `records/{id}/receipt/`, `records/{id}/cancel/` |
| Transactions | `/api/v1/transactions/` | `ledger/` |
| Grievances | `/api/v1/grievances/` | `records/`, `records/{id}/update-status/`, `escalate/`, `reopen/`, `add-comment/` |
| Inspections | `/api/v1/inspections/` | `records/`, `records/{id}/submit/` |
| Notifications | `/api/v1/notifications/` | `items/`, `items/{id}/mark-read/`, `items/mark-all-read/` |
| Reports | `/api/v1/reports/` | `dashboard/`, `export/distributions/?export_format=csv|xlsx|pdf` |
| Audit | `/api/v1/audit/` | `logs/` |

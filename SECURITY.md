# Security Policy

## Implemented Controls
- **Authentication:** JWT access & refresh tokens with rotation and blacklisting on logout.
- **Authorization:** Role-based + granular permission checks + backend organizational scope filtering (state, district, mandal, warehouse, shop, personal beneficiary).
- **Data Privacy:** Aadhaar numbers are never stored in plaintext; only masked values (`XXXX-XXXX-1234`) and salted SHA-256 verification digests are persisted.
- **Concurrency & Integrity:** `select_for_update()` row locking and `@transaction.atomic` prevent negative inventory and duplicate distributions (idempotency keys).
- **Auditability:** Immutable `AuditLog` entries record actor, action, target, before/after state, IP address, and reference ID.

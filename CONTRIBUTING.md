# Contributing to RationTrack

1. Fork or branch from `develop`.
2. Follow PEP 8 (`flake8`, `black`, `isort`) for backend Python and ESLint + strict TypeScript for frontend.
3. All business logic must reside in `services.py` with atomic database transactions for inventory and distribution operations.
4. Every protected endpoint must enforce RBAC permissions and organizational scope.
5. Add automated `pytest` or `vitest` tests for every new feature or bug fix.

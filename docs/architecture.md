# System Architecture

RationTrack follows a decoupled client-server architecture with a modular Django REST Framework backend and a feature-based React + TypeScript SPA frontend.

```mermaid
flowchart LR
  UI["React + Vite + TypeScript SPA"] -->|REST + JWT| API["Django REST Framework API"]
  API --> RBAC["RBAC & Scope Layer"]
  RBAC --> Services["Domain Service Layer (@transaction.atomic)"]
  Services --> DB[("MySQL 8.0 / SQLite")]
  API --> Redis[("Redis Cache & Broker")]
  Redis --> Celery["Celery Background Workers"]
```

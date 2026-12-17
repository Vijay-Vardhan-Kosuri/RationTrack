# RationTrack – Public Distribution Management System

RationTrack is a full-stack Public Distribution System (PDS) management platform connecting government administrators, district and mandal supply officers, warehouse managers, fair price shop dealers, PDS inspectors, and ration card beneficiaries.

## Technology Stack
- **Frontend:** React 18, TypeScript, Vite, Tailwind CSS, React Router, Axios, TanStack Query, Zustand, Recharts, React Hook Form, Zod, Lucide React
- **Backend:** Python, Django 5, Django REST Framework, Simple JWT, Django Filter, drf-spectacular (OpenAPI/Swagger), Celery, Redis
- **Database:** MySQL 8.0 (primary production), SQLite (isolated test runner / local quickstart)
- **DevOps:** Docker, Docker Compose, GitHub Actions CI/CD

## Quick Start (Local Development)

### 1. Backend
```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate  # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver 8000
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

- **Frontend App:** http://localhost:5173
- **Swagger UI:** http://localhost:8000/api/docs/
- **OpenAPI Schema:** http://localhost:8000/api/schema/
- **Health Check:** http://localhost:8000/health/

## Development-Only Demo Accounts
All seeded demo accounts use password `Demo@12345` (development only; never use in production):
- **Super Admin:** `superadmin@rationtrack.gov.in`
- **State Administrator:** `stateadmin@rationtrack.gov.in`
- **District Supply Officer:** `dso.hyd@rationtrack.gov.in`
- **Mandal Supply Officer:** `mso.amberpet@rationtrack.gov.in`
- **Warehouse Manager:** `warehouse.hyd@rationtrack.gov.in`
- **Fair Price Shop Dealer:** `dealer.fps101@rationtrack.gov.in`
- **PDS Inspector:** `inspector.hyd@rationtrack.gov.in`
- **Beneficiary:** `beneficiary1@rationtrack.gov.in`

## Documentation
See `docs/` for architecture, ER diagrams, RBAC matrix, API inventory, installation, deployment, CI/CD, and test inventory.

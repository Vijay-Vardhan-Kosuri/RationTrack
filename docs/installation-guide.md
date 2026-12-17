# Installation Guide

1. Clone the repository and copy `.env.example` to `.env`.
2. Create a Python virtual environment in `backend/.venv`, install `backend/requirements.txt`, run `python manage.py migrate`, and run `python manage.py seed_demo_data`.
3. Run `npm install` inside `frontend/` and start `npm run dev`.
4. Access the application at `http://localhost:5173`.

# CI/CD Documentation

GitHub Actions workflows in `.github/workflows/` automate:
- `backend-ci.yml`: flake8, black, Django system/migration checks, pytest + coverage artifact.
- `frontend-ci.yml`: TypeScript check, Vitest + coverage, Vite production build artifact.
- `integration-tests.yml`: MySQL 8.0 + Redis service containers, migrations, seed data, integration suite.
- `security-checks.yml`: Bandit static analysis and `npm audit`.
- `code-quality.yml`: isort and flake8 checks on PRs.

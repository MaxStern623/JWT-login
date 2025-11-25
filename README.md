# 📦 Project Setup

---

# 🧩 1. Install Homebrew (Mac Only)

> Skip this step if you're on Windows.

Homebrew is a package manager for macOS.  
You’ll use it to easily install Git, Python, Docker, etc.

**Install Homebrew:**

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

# Fast API Calculator — JWT Login Example

This repository is a small FastAPI application demonstrating:

- JWT-based authentication (register & login)
- A simple calculator API (addition, subtraction, multiplication, division)
- Front-end templates for register/login/dashboard (Jinja2)
- Playwright E2E tests for UI flows
- CI pipeline that runs tests and builds/pushes a Docker image

It's intended as an educational example for building a full-stack feature with authentication, tests, and CI/CD.

## Features

- Register and login endpoints (`/auth/register`, `/auth/login`) that return JSON responses including JWT tokens.
- Protected calculation endpoints (`/calculations`) that require a Bearer token.
- Templates at `/register` and `/login` that use client-side validation and store tokens in `localStorage`.
- Playwright-based E2E tests under `tests/e2e/` that exercise the registration and login flows.

## Quickstart (local development)

Prerequisites:

- Python 3.10+
- Docker & Docker Compose (for local Postgres)
- Node/Playwright is not required globally because Playwright is installed in the Python environment via `playwright` package

Steps to run locally:

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies and Playwright browsers:

```bash
pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install --with-deps
```

3. Set required environment variables (example):

```bash
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/fastapi_db
export JWT_SECRET_KEY="your-32+char-access-secret"
export JWT_REFRESH_SECRET_KEY="your-32+char-refresh-secret"
export ACCESS_TOKEN_EXPIRE_MINUTES=30
export REFRESH_TOKEN_EXPIRE_DAYS=7
export BCRYPT_ROUNDS=12
```

4. Start a Postgres database (recommended via docker-compose):

```bash
docker-compose up -d db
# Wait until Postgres is healthy
```

5. Initialize the database and start the app:

```bash
python -m app.database_init
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Open http://127.0.0.1:8000 in your browser and visit `/register` and `/login`.

## Run E2E tests locally (helper)

I've added a helper script to mirror the CI flow. From the repo root:

```bash
chmod +x dev/run_e2e.sh
./dev/run_e2e.sh   # brings up DB, installs deps, starts server, runs e2e tests
```

Use `./dev/run_e2e.sh --no-build` to skip `docker-compose up -d` (if DB already running).

## Tests

- Unit tests: `pytest tests/unit/`
- Integration tests: `pytest tests/integration/`
- E2E tests (Playwright): `pytest tests/e2e/` or use the helper script above

CI (GitHub Actions) installs Playwright browsers and runs the full test suite, then builds and pushes a Docker image when tests and security scans pass.

## Important Endpoints

- `GET /` — Home page (template)
- `GET /register` — Registration page (template)
- `POST /auth/register` — Register a user (JSON)
- `GET /login` — Login page (template)
- `POST /auth/login` — Login and receive access/refresh tokens (JSON)
- `GET /dashboard` — Dashboard page (template — protected client-side)
- `POST /calculations` — Create a calculation (protected; Bearer token required)

## Environment variables

| Install Git                     | `brew install git` or Git for Windows installer |
| Configure Git Global Username  | `git config --global user.name "Your Name"`      |
| Configure Git Global Email     | `git config --global user.email "you@example.com"` |
| Clone Repository                | `git clone <repo-url>`                          |
| Create Virtual Environment     | `python3 -m venv venv`                           |
| Activate Virtual Environment   | `source venv/bin/activate` / `venv\Scripts\activate.bat` |
| Install Python Packages        | `pip install -r requirements.txt`               |
| Build Docker Image              | `docker build -t <image-name> .`                |

## Docker

The project includes a `Dockerfile` and `docker-compose.yml` for local development. The container runs `uvicorn` and exposes port 8000.

Build locally:

```bash
docker build -t fastapi-calculator .
docker run -e DATABASE_URL="$DATABASE_URL" -p 8000:8000 fastapi-calculator
```

## CI/CD

- GitHub Actions workflow (`workflows/test.yml`) runs tests against a Postgres service, installs Playwright browsers, and runs unit/integration/e2e tests.
- If tests and security scans pass, the workflow builds and pushes a Docker image to Docker Hub (configured via repository secrets).

## Contributing

If you want to contribute, fork the repo, create a feature branch, add tests where appropriate, and open a pull request.

## License

This project is distributed under the terms of the included `LICENSE` file.

---

If you'd like more detail in any section (API examples, Postman collection, or GitHub Actions artifacts for Playwright traces), tell me which and I'll add it.

| Run Docker Container            | `docker run -it --rm <image-name>`               |
| Push Code to GitHub             | `git add . && git commit -m "message" && git push` |

---

# 📋 Notes

- Install **Homebrew** first on Mac.
- Install and configure **Git** and **SSH** before cloning.
- Use **Python 3.10+** and **virtual environments** for Python projects.
- **Docker** is optional depending on the project.

---

# 📎 Quick Links

- [Homebrew](https://brew.sh/)
- [Git Downloads](https://git-scm.com/downloads)
- [Python Downloads](https://www.python.org/downloads/)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- [GitHub SSH Setup Guide](https://docs.github.com/en/authentication/connecting-to-github-with-ssh)

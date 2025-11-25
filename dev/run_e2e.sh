#!/usr/bin/env bash
set -euo pipefail

# dev/run_e2e.sh
# Helper script to run E2E tests locally using Docker Compose and Playwright.
# Usage: ./dev/run_e2e.sh [--no-build]

NO_BUILD=false
while [[ $# -gt 0 ]]; do
  case $1 in
    --no-build)
      NO_BUILD=true
      shift
      ;;
    *)
      echo "Unknown arg: $1"
      exit 1
      ;;
  esac
done

echo "Starting E2E run helper..."

ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT_DIR"

# 1) Ensure docker-compose db is running
if [ "$NO_BUILD" = false ]; then
  echo "Bringing up Postgres DB via docker-compose..."
  docker-compose up -d db
else
  echo "Skipping docker-compose up (NO_BUILD=true)"
fi

# Wait for Postgres
echo "Waiting for Postgres to be ready..."
RETRIES=30
COUNT=0
until docker exec $(docker-compose ps -q db) pg_isready -U postgres > /dev/null 2>&1 || [ $COUNT -ge $RETRIES ]; do
  sleep 1
  COUNT=$((COUNT+1))
  echo -n '.'
done
if [ $COUNT -ge $RETRIES ]; then
  echo "Postgres not ready after ${RETRIES}s" >&2
  exit 1
fi
echo "\nPostgres is ready."

# 2) Create venv and install dependencies (if not already)
python -m venv .venv || true
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install --with-deps

# 3) Initialize DB tables
python -m app.database_init || true

# 4) Start the app (uvicorn) in the background
echo "Starting uvicorn..."
uvicorn app.main:app --host 127.0.0.1 --port 8000 --log-level info &
UVICORN_PID=$!
sleep 1

# Wait for /health
HEALTH_URL="http://127.0.0.1:8000/health"
COUNT=0
until curl -fsS "$HEALTH_URL" >/dev/null 2>&1 || [ $COUNT -ge $RETRIES ]; do
  sleep 1
  COUNT=$((COUNT+1))
  echo -n '.'
done
if [ $COUNT -ge $RETRIES ]; then
  echo "App health endpoint not ready after ${RETRIES}s" >&2
  kill $UVICORN_PID || true
  exit 1
fi

# 5) Run E2E tests
echo "Running Playwright E2E tests..."
pytest tests/e2e/ -q
EXIT_CODE=$?

# 6) Cleanup
echo "Cleaning up..."
kill $UVICORN_PID || true
if [ "$NO_BUILD" = false ]; then
  docker-compose down
fi

exit $EXIT_CODE

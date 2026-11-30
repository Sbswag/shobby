# Shobby E-Commerce (FastAPI + React + PostgreSQL)

Full-stack e-commerce platform built with a **Python FastAPI** backend using **PostgreSQL (`psycopg`)** for authentication, products, carts, orders, and newsletter subscribers, paired with **React + Vite** applications for the storefront and admin dashboard.

## Project Structure

- `backend/` — FastAPI REST API (`main.py`):
  - `db/postgres_repo.py` (`PostgresAuthRepository`, `PostgresStoreRepository`): PostgreSQL tables (`users`, `products`, `carts`, `orders`, `newsletter_subscribers`).
  - `db/mongo_repo.py` (`MongoStoreRepository`): Optional MongoDB store backend (only used if `DATA_BACKEND=mongodb`).
  - `tests/test_api.py`: Pytest suite verifying API endpoints and PostgreSQL repository wiring.
- `frontend/` — Shobby React Storefront (Vite, port `3000`).
- `admin/` — Shobby Admin Dashboard for product inventory and uploads (Vite, port `5173`).

## 1. Backend Setup (FastAPI + PostgreSQL)

```powershell
cd backend
copy .env.example .env
```

Configure PostgreSQL in `.env`:
- `DATA_BACKEND=postgres` (default — uses PostgreSQL for everything)
- `POSTGRES_DSN=postgresql://postgres:postgres@localhost:5432/ecommerce`

Run the API server:

```powershell
.\.venv\Scripts\python.exe main.py
```

The API runs on `http://localhost:4000` (interactive docs at `http://localhost:4000/docs`). On startup it creates all PostgreSQL tables (`users`, `products`, `carts`, `orders`, `newsletter_subscribers`) and seeds the 36 catalog products if empty.

Run backend tests:

```powershell
.\.venv\Scripts\pytest.exe tests\test_api.py -v
```

## 2. React Storefront Setup (`frontend/`)

```powershell
cd frontend
npm install
npm run dev
```

Runs on `http://localhost:3000`.

## 3. React Admin Setup (`admin/`)

```powershell
cd admin
npm install
npm run dev
```

Runs on `http://localhost:5173`.

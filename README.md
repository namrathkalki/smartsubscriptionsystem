# Smart Subscription Management System

A full-stack web application for managing recurring subscriptions — track expenses, renewal dates, payments, and get reminders, all in one place.

## Tech Stack

| Layer    | Technology |
|----------|------------|
| Frontend | React 18, Vite, Tailwind CSS, React Router, Axios, Recharts, Lucide icons |
| Backend  | Python, FastAPI, SQLAlchemy, Pydantic, JWT auth, Argon2 hashing |
| Database | PostgreSQL 16 (Docker) |
| Jobs     | APScheduler (renewal reminders) + SMTP email |
| Migrations | Alembic |

## Features

- JWT authentication with Argon2 password hashing
- Subscription CRUD with 5 billing cycles, 8+ categories, search & filters
- Payment recording and history with filters and monthly summaries
- Dashboard with real statistics, spending charts, upcoming renewals
- Analytics: monthly/yearly expenses, category & subscription breakdowns, CSV export
- Renewal notifications (in-app + email) with configurable 1/3/7-day reminders and deduplication
- Light/dark mode, fully responsive

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── core/        # config, security (JWT/Argon2), auth deps
│   │   ├── database/    # engine, session, Base
│   │   ├── models/      # User, Category, Subscription, Payment, Notification
│   │   ├── schemas/     # Pydantic request/response models
│   │   ├── routers/     # auth, subscriptions, payments, dashboard, analytics, notifications, categories
│   │   ├── services/    # seed data, scheduler, email
│   │   └── utils/       # renewal date calculator
│   ├── alembic/         # database migrations
│   ├── tests/           # pytest suite (32 tests)
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   └── src/
│       ├── components/  # layout, dashboard, subscriptions, payments, common
│       ├── pages/       # all 13 app pages
│       ├── services/    # Axios API client + endpoint modules
│       ├── context/     # AuthContext, ThemeContext
│       └── App.jsx
├── docs/                # SRS, test cases, diagrams
└── docker-compose.yml   # PostgreSQL
```

## Getting Started (Windows / PowerShell)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker Desktop

### 1. Start the database

```powershell
docker compose up -d
```

### 2. Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env        # then edit SECRET_KEY
alembic upgrade head
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

### 3. Frontend

```powershell
cd frontend
copy .env.example .env
npm install
npm run dev
```

App: http://localhost:5173

## Running Tests

```powershell
cd backend
.\venv\Scripts\Activate.ps1
pytest tests/ -v
```

## Email Reminders (optional)

In `backend/.env` set `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `EMAIL_FROM`.
For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833). If left blank, reminders are still created in-app and email sending is skipped.

## Deployment

### Backend + Database → Render (Blueprint — recommended)

`render.yaml` at the repo root defines both the FastAPI web service and a managed PostgreSQL database.

1. Push the repo to GitHub.
2. Render Dashboard → **New → Blueprint** → select the repo.
3. When prompted, provide `SECRET_KEY` (generate: `python -c "import secrets; print(secrets.token_urlsafe(48))"`).
4. After the first deploy, set `FRONTEND_URL` to your Vercel URL and redeploy.

Manual alternative: create a Web Service (`rootDir: backend`, build `pip install -r requirements.txt`, start `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`) plus a separate PostgreSQL instance; set the same env vars listed in `render.yaml`.

Health check: `GET /api/health`.

### Frontend → Vercel

1. Import the repo; set **Root Directory** to `frontend`.
2. Framework preset: Vite. Build: `npm run build`, output: `dist`.
3. Environment variable: `VITE_API_URL=https://<your-backend>.onrender.com/api`
4. `frontend/vercel.json` already configures SPA rewrites (deep links survive refresh) and asset caching.

### Environment variables

See `backend/.env.example`, `frontend/.env.example`, `frontend/.env.production.example`, and `render.yaml` for the full list. Production requires `ENVIRONMENT=production`, a strong `SECRET_KEY` (≥32 chars), and a non-local `DATABASE_URL` — the app refuses to boot otherwise.

## API Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register user |
| POST | `/api/auth/login` | Get JWT |
| GET/PATCH | `/api/auth/me` | Profile read/update |
| GET/POST | `/api/subscriptions` | List (search/filter) / create |
| GET/PUT/DELETE | `/api/subscriptions/{id}` | Detail / update / delete |
| GET/POST | `/api/payments` | List / record payment |
| GET | `/api/payments/summary/monthly` | Monthly totals |
| GET | `/api/dashboard/summary` `/expenses` `/upcoming-renewals` | Dashboard data |
| GET | `/api/analytics/monthly` `/yearly` `/categories` `/subscriptions` `/export` | Reports + CSV |
| GET/PATCH | `/api/notifications` `/notifications/{id}/read` | Notifications |
| GET/POST | `/api/categories` | Categories |

All user-specific endpoints enforce ownership — users can only access their own data.

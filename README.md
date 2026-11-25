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

- **Frontend → Vercel**: import the `frontend/` folder, set `VITE_API_URL` to your backend URL.
- **Backend → Render**: create a Web Service from `backend/`, add a PostgreSQL database, set env vars from `.env.example`, run `alembic upgrade head` as the start command prefix (`alembic upgrade head && uvicorn app.main:app`).
- Update `FRONTEND_URL` in backend env to your Vercel domain for CORS.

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

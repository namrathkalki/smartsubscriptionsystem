# Software Requirements Specification — Smart Subscription Management System

## 1. Abstract

The Smart Subscription Management System is a web application that helps users centrally manage all recurring subscriptions (Netflix, Spotify, cloud storage, etc.). It tracks expenses, renewal dates, payment history, sends renewal reminders, and provides analytics to help users control recurring spending.

## 2. Introduction

Modern consumers subscribe to many digital services. Without centralized tracking, users forget renewals, lose track of spending, and pay for unused services. This system provides a single dashboard for all subscriptions.

## 3. Problem Statement

- Subscription details scattered across emails, cards, and apps
- Unexpected renewal charges
- No visibility into total monthly/yearly recurring cost
- Manual tracking via spreadsheets is error-prone
- No payment history or spending analytics

## 4. Objectives

- Centralized subscription management
- Automatic expense calculation (monthly/yearly normalized)
- Renewal reminders before billing dates
- Payment history tracking
- Spending analytics and CSV export

## 5. Existing System

Manual methods: bank statements, email receipts, spreadsheets, mobile app store subscription lists — fragmented, no unified view, no reminders across services.

## 6. Proposed System

A web app with role-based user accounts where each user manages their own subscriptions, payments, and notifications through a responsive dashboard.

## 7. Scope

In scope: user auth, subscription CRUD, payment recording, notifications/reminders, analytics, CSV export.
Out of scope: real payment processing, bank syncing, multi-user families/teams.

## 8. Functional Requirements

| ID | Requirement |
|----|-------------|
| FR-1 | User registration, login, logout with JWT |
| FR-2 | Password hashing with Argon2 |
| FR-3 | Add/edit/delete/view subscriptions |
| FR-4 | Billing cycles: weekly, monthly, quarterly, half-yearly, yearly |
| FR-5 | Categories with predefined + custom options |
| FR-6 | Search and filter subscriptions |
| FR-7 | Record payments with status/method/reference |
| FR-8 | Payment history with filters |
| FR-9 | Dashboard statistics from live data |
| FR-10 | Renewal reminders (1/3/7 days) in-app + email |
| FR-11 | Analytics: monthly/yearly/category/subscription |
| FR-12 | CSV export of payments |
| FR-13 | Profile management and settings |
| FR-14 | Dark mode, responsive design |

## 9. Non-Functional Requirements

- Security: JWT, Argon2, input validation, ownership checks, CORS, no secrets in responses
- Performance: indexed queries, pagination
- Reliability: deduplicated notifications, graceful scheduler errors
- Usability: clean SaaS-style UI, loading/error/empty states
- Maintainability: modular FastAPI routers, Alembic migrations, pytest coverage

## 10. Software & Hardware Requirements

- Python 3.11+, Node.js 18+, Docker Desktop, modern browser
- Any PC with 8GB RAM; backend ~200MB, frontend static build

## 11. Feasibility Study

- **Technical**: all components are standard, well-documented open-source tools — feasible
- **Economic**: zero licensing cost; free tiers suffice for deployment
- **Operational**: intuitive UI, minimal training needed

## 12. System Architecture

```
React SPA (Vite) ──HTTP/JSON──▶ FastAPI ──SQLAlchemy──▶ PostgreSQL
                                    │
                    APScheduler ──▶ Notification + SMTP email
```

Three-tier: presentation (React), application (FastAPI), data (PostgreSQL).

## 13. Modules

1. **Authentication** — register, login, JWT, profile
2. **Dashboard** — stats, charts, renewals, recent activity
3. **Subscriptions** — CRUD, filters, status management
4. **Payments** — recording, history, summaries
5. **Notifications** — reminders, email, read status
6. **Analytics** — charts, comparisons, CSV export

## 14. Database Design

Tables: `users`, `categories`, `subscriptions`, `payments`, `notifications`
(see `backend/app/models/` — full ER details in test documentation)

Key relationships: User 1—N Subscription, Category 1—N Subscription,
Subscription 1—N Payment, User 1—N Notification.

## 15. Testing

32 automated pytest cases covering auth, CRUD, payments, analytics,
isolation, and renewal math — see `docs/test-cases.md`.

## 16. Future Enhancements

- Family/team shared subscriptions
- Bank/email auto-import of transactions
- Price-change alerts
- Multi-currency normalization
- Mobile app (React Native)
- Push notifications

## 17. References

- FastAPI docs (fastapi.tiangolo.com)
- SQLAlchemy 2.0 docs
- React docs, Tailwind CSS docs, Recharts docs
- APScheduler docs

# Test Cases — Smart Subscription Management System

All tests are automated in `backend/tests/` and run with `pytest tests/ -v`.
32 tests total — all passing.

## Authentication

| TC | Test | Steps | Expected | Status |
|----|------|-------|----------|--------|
| TC-01 | User registration | POST /api/auth/register with valid data | 201, user returned, no password fields | Pass |
| TC-02 | Duplicate email | Register same email twice | 400 "Email is already registered" | Pass |
| TC-03 | Short password | Register with password < 8 chars | 422 validation error | Pass |
| TC-04 | Valid login | POST /api/auth/login correct creds | 200 + access_token | Pass |
| TC-05 | Wrong password | Login with incorrect password | 401 | Pass |
| TC-06 | Unknown email | Login with unregistered email | 401 | Pass |
| TC-07 | No token access | GET /api/auth/me without token | 401 | Pass |
| TC-08 | Invalid token | GET /api/auth/me with garbage JWT | 401 | Pass |
| TC-09 | Profile fetch | GET /api/auth/me with valid token | 200, user data | Pass |

## Subscriptions

| TC | Test | Expected | Status |
|----|------|----------|--------|
| TC-10 | Create subscription | 201, auto renewal_date computed | Pass |
| TC-11 | List subscriptions | 200, total + items | Pass |
| TC-12 | Search | ?search= filters by name | Pass |
| TC-13 | Update status/amount | PUT changes fields | Pass |
| TC-14 | Delete | 204 then GET → 404 | Pass |
| TC-15 | User isolation | Other user gets 404 on all ops | Pass |
| TC-16 | Categories list | 8 seeded categories | Pass |
| TC-17 | Unauthenticated create | 401 | Pass |
| TC-18 | Invalid billing cycle | 422 | Pass |

## Payments

| TC | Test | Expected | Status |
|----|------|----------|--------|
| TC-19 | Record payment | 201 with subscription info | Pass |
| TC-20 | List payments | 200, total + items | Pass |
| TC-21 | Foreign subscription payment | 404 | Pass |
| TC-22 | Monthly summary | Grouped totals per month | Pass |
| TC-23 | Unauthenticated | 401 | Pass |

## Dashboard, Analytics & Notifications

| TC | Test | Expected | Status |
|----|------|----------|--------|
| TC-24 | Dashboard summary | All stat keys present | Pass |
| TC-25 | Dashboard expenses | Monthly totals list | Pass |
| TC-26 | Analytics endpoints | monthly/yearly/categories/subscriptions all 200 | Pass |
| TC-27 | CSV export | text/csv with header row | Pass |
| TC-28 | Notifications list + unread count | 200 responses | Pass |
| TC-29 | Weekly renewal calc | start+7d | Pass |
| TC-30 | Monthly renewal calc | next month same day | Pass |
| TC-31 | Quarterly renewal calc | +3 months, month-end clamp | Pass |
| TC-32 | Yearly renewal calc | +1 year | Pass |

## Manual UI Test Checklist

- [ ] Register → auto-login → dashboard loads
- [ ] Add subscription via form → appears in list
- [ ] Edit subscription → changes persist
- [ ] Delete subscription → confirmation dialog → removed
- [ ] Record payment → appears in history
- [ ] Dashboard charts render with data
- [ ] Analytics CSV downloads
- [ ] Dark mode toggle works and persists
- [ ] Mobile sidebar opens/closes
- [ ] Expired token redirects to login

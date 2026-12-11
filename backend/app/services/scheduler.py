import logging
from datetime import timedelta

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.database.session import SessionLocal
from app.models.notification import Notification
from app.models.subscription import Subscription, SubscriptionStatus
from app.models.user import User
from app.services.email import send_email
from app.utils.dates import today_ist
from app.utils.renewals import next_renewal

logger = logging.getLogger(__name__)

# Single-process scheduler; max_instances guards against duplicate runs
# even if the app is ever scaled to multiple workers.
scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


def _user_reminder_days(user: User) -> list[int]:
    try:
        days = [int(d) for d in user.reminder_days.split(",") if d.strip()]
    except ValueError:
        days = [1, 3, 7]
    return sorted({d for d in days if d > 0}) or [1, 3, 7]


def check_renewal_reminders() -> None:
    """Create in-app notifications (and send emails) for upcoming renewals.

    Runs on a schedule. For each active subscription whose renewal falls on a
    user's configured reminder day (e.g. 1, 3 or 7 days before renewal), a
    notification is created unless one already exists for that reminder date —
    preventing duplicates.
    """
    db: Session = SessionLocal()
    try:
        today = today_ist()
        subs = db.scalars(
            select(Subscription)
            .options(joinedload(Subscription.user))
            .where(Subscription.status == SubscriptionStatus.ACTIVE)
        ).all()

        for sub in subs:
            user = sub.user
            for days in _user_reminder_days(user):
                reminder_date = sub.renewal_date - timedelta(days=days)
                if reminder_date != today:
                    continue

                exists = db.scalar(
                    select(Notification.id).where(
                        Notification.subscription_id == sub.id,
                        Notification.scheduled_date == reminder_date,
                    )
                )
                if exists:
                    continue

                title = f"Renewal reminder: {sub.service_name}"
                message = (
                    f"Your subscription '{sub.service_name}' ({sub.amount} {sub.currency}) "
                    f"renews on {sub.renewal_date.isoformat()} — in {days} day(s)."
                )
                db.add(
                    Notification(
                        user_id=user.id,
                        subscription_id=sub.id,
                        title=title,
                        message=message,
                        scheduled_date=reminder_date,
                        status="unread",
                    )
                )
                db.commit()

                import asyncio

                asyncio.run(
                    send_email(
                        user.email,
                        title,
                        f"{message}\n\nManage your subscriptions: {settings.FRONTEND_URL}",
                    )
                )
                logger.info("Sent renewal reminder for subscription %s to %s", sub.id, user.email)
    except Exception:
        logger.exception("Renewal reminder check failed")
    finally:
        db.close()


def advance_renewal_dates() -> None:
    """Advance renewal_date for subscriptions whose renewal has passed."""
    db: Session = SessionLocal()
    try:
        today = today_ist()
        subs = db.scalars(
            select(Subscription).where(
                Subscription.status == SubscriptionStatus.ACTIVE,
                Subscription.renewal_date < today,
            )
        ).all()
        for sub in subs:
            sub.renewal_date = next_renewal(sub.start_date, sub.billing_cycle, today)
        db.commit()
    except Exception:
        logger.exception("Renewal date advancement failed")
    finally:
        db.close()


def start_scheduler() -> None:
    if not settings.SCHEDULER_ENABLED or scheduler.running:
        return
    scheduler.add_job(
        check_renewal_reminders,
        "interval",
        minutes=settings.REMINDER_CHECK_INTERVAL_MINUTES,
        id="renewal_reminders",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.add_job(
        advance_renewal_dates,
        "interval",
        hours=24,
        id="advance_renewals",
        replace_existing=True,
        max_instances=1,
        coalesce=True,
    )
    scheduler.start()
    logger.info("Scheduler started")


def stop_scheduler() -> None:
    if scheduler.running:
        scheduler.shutdown(wait=False)

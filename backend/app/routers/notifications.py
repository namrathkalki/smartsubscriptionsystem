from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.database.session import get_db
from app.models.notification import Notification
from app.models.user import User
from app.schemas.notification import NotificationOut

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


def _get_owned(db: Session, notif_id: int, user: User) -> Notification:
    notif = db.scalar(
        select(Notification).where(Notification.id == notif_id, Notification.user_id == user.id)
    )
    if notif is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    return notif


@router.get("", response_model=list[NotificationOut])
def list_notifications(
    unread_only: bool = Query(default=False),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = select(Notification).where(Notification.user_id == current_user.id)
    if unread_only:
        query = query.where(Notification.status == "unread")
    return db.scalars(
        query.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
    ).all()


@router.get("/unread-count")
def unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = db.scalar(
        select(func.count(Notification.id)).where(
            Notification.user_id == current_user.id, Notification.status == "unread"
        )
    )
    return {"unread": count or 0}


@router.patch("/{notif_id}/read", response_model=NotificationOut)
def mark_as_read(
    notif_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    notif = _get_owned(db, notif_id, current_user)
    notif.status = "read"
    db.commit()
    db.refresh(notif)
    return notif

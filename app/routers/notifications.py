from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.models.notification import Notification

from app.schemas.notification import NotificationResponse
from app.dependencies.rbac import get_current_user



router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get('/my', response_model=list[NotificationResponse], status_code=status.HTTP_200_OK)
def get_notifications(
        limit: int = 10,
        offset: int = 0,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    query = db.query(Notification).filter(
        Notification.user_id == current_user.id
    )
    notifications = query.limit(limit).offset(offset).all()

    return notifications


@router.put('/{notification_id}/read', response_model=NotificationResponse, status_code=status.HTTP_200_OK)
def read_notification(
        notification_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user.id
    ).first()
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found.")

    notification.is_read = True

    db.commit()
    db.refresh(notification)

    return notification

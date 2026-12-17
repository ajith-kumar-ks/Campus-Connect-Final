from sqlalchemy.orm import Session

from backend.app.models.notification import Notification


def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    notification_type: str,
    related_event_id: int | None = None
):

    notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=notification_type,
        related_event_id=related_event_id
    )

    db.add(notification)

    return notification
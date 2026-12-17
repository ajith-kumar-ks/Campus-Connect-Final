from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from backend.app.db.dependencies import get_db, get_current_user
from backend.app.models.user import User
from backend.app.models.notification import Notification
from backend.app.schemas.notification import NotificationResponse


router = APIRouter(
    prefix="/notifications",
    tags=['Notifications']
)


@router.get('/', response_model=list[NotificationResponse])
def get_notifications(limit:int=Query(20, ge=1, le=100), unread_only:bool=False, current_user:User=Depends(get_current_user), db:Session=Depends(get_db)):
    query = select(Notification).where(Notification.user_id==current_user.id)

    if unread_only:
        query = query.where(Notification.is_read==False)

    query = query.order_by(Notification.created_at.desc()).limit(limit)

    return db.scalars(query).all()


@router.get('/unread-count')
def get_unread_count(current_user:User=Depends(get_current_user), db:Session=Depends(get_db)):
    query = select(Notification).where(
        Notification.user_id==current_user.id,
        Notification.is_read == False
    )

    count = db.scalar(select(func.count()).select_from(query.subquery()))

    return {'unread_count': count}


@router.patch('/{notification_id}/read')
def mark_as_read(notification_id:int, current_user:User=Depends(get_current_user), db:Session=Depends(get_db)):

    query = select(Notification).where(Notification.user_id==current_user.id, Notification.id==notification_id)

    notification = db.scalar(query)

    if notification is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Notification not found'
        )

    notification.is_read = True

    db.commit()

    return {"message": "Notification marked as read"}


@router.patch('/read-all')
def mark_as_read(current_user:User=Depends(get_current_user), db:Session=Depends(get_db)):

    query = select(Notification).where(Notification.user_id==current_user.id, Notification.is_read==False)

    notifications = db.scalars(query).all()

    for notification in notifications:
        notification.is_read = True
    

    db.commit()

    return {"message": "All Notifications marked as read"}

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from datetime import datetime

from backend.app.models.event import Event
from backend.app.models.club import Club
from backend.app.models.club_membership import ClubMembership
from backend.app.models.registration import Registration
from backend.app.services.notification import create_notification
from backend.app.schemas.event import EventCreate, EventUpdate

def create_event(
    club_id: int,
    creator_id: int,
    event_data: EventCreate,
    db: Session
):

    # Verify that the club exists
    club = db.get(Club, club_id)

    if not club or not club.is_active:
        raise HTTPException(
            status_code=404,
            detail="Club not found or inactive"
        )

    # Convert Pydantic data into a dictionary
    event_dict = event_data.model_dump()    #Pydantic validates the request and model_dump() converts it into a Python dictionary.

    # Create SQLAlchemy object. The ** operator unpacks the dictionary into keyword arguments.
    new_event = Event(
        **event_dict,   
        club_id=club_id,
        created_by_id=creator_id
    )

    db.add(new_event)

    db.commit()

    db.refresh(new_event)

    return new_event




def get_event(
    event_id: int,
    db: Session
):

    event = db.get(Event, event_id)

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event


    
def update_event(
    club_id: int,
    event_id: int,
    event_data: EventUpdate,
    db: Session
):
    
    event = get_event(event_id, db)

    # Ensure the event belongs to this club
    if event.club_id != club_id:
        raise HTTPException(
            status_code=404,
            detail="Event not found in this club"
        )

    if event.status in ["completed", "cancelled"]:
        raise HTTPException(
            status_code=409,
            detail="Cannot update a completed or cancelled event"
        )


    update_data = event_data.model_dump(
        exclude_unset=True
    )

    # Validate the complete date combination,
    # including fields not supplied in the PATCH request.
    new_start = update_data.get("start_time", event.start_time)
    new_end = update_data.get("end_time", event.end_time)
    new_deadline = update_data.get(
        "registration_deadline",
        event.registration_deadline
    )

    if new_end <= new_start:
        raise HTTPException(
            status_code=422,
            detail="End time must be after start time"
        )

    if new_deadline > new_start:
        raise HTTPException(
            status_code=422,
            detail="Registration deadline must be before event start"
        )

# Identify important changes before applying updates
    important_fields = {
        "start_time": "Event schedule has changed",
        "end_time": "Event schedule has changed",
        "venue": "Event venue has changed",
        "registration_deadline": "Registration deadline has changed"
    }

    changed_fields = {
        key: value
        for key, value in update_data.items()
        if key in important_fields and value != getattr(event, key)
    }

    # Apply updates
    for key, value in update_data.items():
        setattr(event, key, value)

    if changed_fields:

        registrations = db.scalars(
            select(Registration).where(
                Registration.event_id == event.id,
                Registration.status == "registered"
            )
        ).all()

        for registration in registrations:
            messages = list(dict.fromkeys(
                important_fields[key] for key in changed_fields
            ))

            create_notification(
                db=db,
                user_id=registration.user_id,
                title="Event Updated",
                message=f"{event.title}: {'; '.join(messages)}.",
                notification_type="event_update",
                related_event_id=event.id
            )

    db.commit()
    db.refresh(event)

    return event
        


def delete_event(
    club_id: int,
    event_id: int,
    db: Session
    ):

    

    event = get_event(event_id, db)

    if event.club_id != club_id:
        raise HTTPException(
            status_code=404,
            detail="Event not found in this club"
        )

    if event.status != "draft":
        raise HTTPException(
            status_code=409,
            detail="Only draft events can be deleted"
        )

    db.delete(event)

    db.commit()

    return {"message": "Event deleted successfully"}





def update_event_status(
    club_id: int,
    event_id: int,
    new_status: str,
    db: Session
):
   
    event = get_event(event_id, db)

    if event.club_id != club_id:
        raise HTTPException(
            status_code=404,
            detail="Event not found in this club"
        )

    allowed_transitions = {
        "draft": ["published", "cancelled"],
        "published": ["cancelled", "completed"],
        "completed": [],
        "cancelled": []
    }

    if new_status not in allowed_transitions[event.status]:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot change event from {event.status} to {new_status}"
        )

    event.status = new_status

    #notify the participants
    if new_status == "cancelled":

        registrations = db.scalars(
            select(Registration).where(
                Registration.event_id == event.id,
                Registration.status == "registered"
            )
        ).all()

        for registration in registrations:
            create_notification(
                db=db,
                user_id=registration.user_id,
                title="Event Cancelled",
                message=f"{event.title} has been cancelled.",
                notification_type="event_cancelled",
                related_event_id=event.id
            )

    #notify the club members
    if event.status == 'published':
        members = db.scalars(
            select(ClubMembership).where(ClubMembership.club_id==event.club_id, ClubMembership.role!='organizer', ClubMembership.status=='active').all()
        )

        for member in members:
            create_notification(
                db=db,
                user_id=ClubMembership.user_id,
                title="Event CPublished",
                message=f"{event.title} has been published.",
                notification_type="event_published",
                related_event_id=event.id
                )    


    db.commit()
    db.refresh(event)

    return event





def list_events(
    db: Session,
    search: str | None = None,
    category: str | None = None,
    club_id: int | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    skip: int = 0,
    limit: int = 10
):

    # Start with published events only
    query = select(Event).where(
        Event.status == "published"
    )

    # Search by title---ilike() performs case-insensitive pattern matching on supported databases.
    if search:
        query = query.where(
            Event.title.ilike(f"%{search}%")
        )

    # Filter by category
    if category:
        query = query.where(
            Event.category == category
        )

    # Filter by club
    if club_id:
        query = query.where(
            Event.club_id == club_id
        )

    # Filter by starting date
    if start_date:
        query = query.where(
            Event.start_time >= start_date
        )

    if end_date:
        query = query.where(
            Event.start_time <= end_date
        )

    # Count matching events before pagination
    total = db.scalar(
        select(func.count()).select_from(
            query.subquery()
        )
    )

    # Apply ordering and pagination
    query = query.order_by(
        Event.start_time.asc()
    ).offset(skip).limit(limit)

    events = db.scalars(query).all()

    return {
        "items": events,
        "total": total or 0,
        "skip": skip,
        "limit": limit
    }

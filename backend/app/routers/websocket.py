
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from sqlalchemy.orm import Session

from backend.app.db.dependencies import get_db
from backend.app.services.websocket_manager import manager
from backend.app.models.user import User

from backend.app.core.security import get_user_id_from_token


router = APIRouter()


@router.websocket("/ws/notifications")
async def notification_socket(
    websocket: WebSocket,
    db: Session = Depends(get_db)
):

    token = websocket.query_params.get("token")

    if not token:
        await websocket.close(code=1008)
        return

    try:
        user_id = get_user_id_from_token(token)
    except ValueError:
        await websocket.close(code=1008)
        return

    user = db.get(User, user_id)

    if user is None or not user.is_active:
        await websocket.close(code=1008)
        return

    # We have finished using the database.
    db.close()

    connected = False

    try:
        await manager.connect(user.id, websocket)
        connected = True

        print(f"User {user.id} connected")

        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        print(f"User {user.id} disconnected")

    finally:
        if connected:
            manager.disconnect(user.id, websocket)

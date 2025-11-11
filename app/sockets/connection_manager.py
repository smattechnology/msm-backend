import socketio
from app.core.config import settings


# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=settings.SOCKETIO_CORS_ALLOWED_ORIGINS,
    logger=True,
    engineio_logger=True
)

# Store connected users
connected_users = {}


def mount_socketio_app(fastapi_app):
    """Mount Socket.IO app to FastAPI"""
    socketio_app = socketio.ASGIApp(
        socketio_server=sio,
        socketio_path=settings.SOCKETIO_PATH
    )

    # Mount Socket.IO app
    fastapi_app.mount("/ws", socketio_app)
    return fastapi_app


@sio.event
async def connect(sid, environ, auth):
    """Handle client connection"""
    print(f"Client connected: {sid}")
    if auth and 'user_id' in auth:
        connected_users[sid] = auth['user_id']
        await sio.emit('user_connected', {'user_id': auth['user_id']})


@sio.event
async def disconnect(sid):
    """Handle client disconnection"""
    print(f"Client disconnected: {sid}")
    if sid in connected_users:
        user_id = connected_users.pop(sid)
        await sio.emit('user_disconnected', {'user_id': user_id})
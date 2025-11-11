from fastapi import APIRouter, Request, Response, HTTPException, status, Depends
from typing import List

from sqlalchemy.orm import Session

from app.api.v1.dependencies.auth_middleware import auth_middleware
from app.db import get_db
from app.security import encrypt_string
from app.services.auth import AuthService
from app.services.device import DeviceService
from app.sockets.connection_manager import sio
from app.schemas.user import LoginRequest
from app.models import AuthSession
from app.types import Status
from app.utils import current_millis
router = APIRouter()


@router.get("")
async def route_auth(
    session: AuthSession = Depends(auth_middleware),
    db: Session = Depends(get_db)
):
    session.last_login = current_millis()
    db.commit()
    db.refresh(session)
    return {
        "status": "success",
        "message": "Successfully logged in.",
        "user": session.user.as_dict()
    }



@router.post("/login")
async def route_login(data: LoginRequest, request: Request, response: Response, db: Session = Depends(get_db)):
    device_service = DeviceService(db=db)
    device = device_service.register_device(request.headers)
    auth_service = AuthService(db=db)
    auth_user = auth_service.authenticate(data)
    session = auth_service.register_session(auth_user.id, device.id)

    token = encrypt_string(str(session.id))

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=60 * 60 * 24 * 7  # 7 days
    )

    return {
        "user": auth_user.as_dict(),
        "message": "Login successful. Please verify your email to activate your account."
    }

@router.get("/logout")
async def logout(
        response: Response,
        session: AuthSession = Depends(auth_middleware),
        db: Session = Depends(get_db)
):
    session.last_login = current_millis()
    session.status = Status.REVOKED
    db.commit()
    db.refresh(session)
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=True,
        samesite="lax"
    )
    return {
        "status": "success",
        "message": "Successfully logged out."
    }
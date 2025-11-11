# app/api/v1/dependencies/auth_middleware.py

from fastapi import Request, HTTPException, status, Depends

from app.db import get_db
from app.models import AuthSession
from app.services.auth import AuthService
from app.utils import current_millis


def auth_middleware(request: Request, db=Depends(get_db)) -> AuthSession:
    auth = AuthService(db)
    session = auth.validate_session(request)
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    session.last_token = current_millis()
    db.commit()
    db.refresh(session)
    return session

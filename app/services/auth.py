import uuid

from fastapi import HTTPException, status,Request
from sqlalchemy.orm import Session

from app.models import User
from app.models import AuthSession
from app.schemas.user import LoginRequest
from app.security import decrypt_string
from app.security.password_hasher import PasswordHasher
from app.services.user import UserService
from app.types import Status


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def validate_session(self, request: Request) -> AuthSession:
        token = request.cookies.get("access_token") or request.headers.get("access_token")

        if token is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
            )

        return self.db.query(AuthSession).filter(AuthSession.id == decrypt_string(token),AuthSession.status == Status.ACTIVE).first()

    def authenticate(self, login_obj: LoginRequest)->User:
        user_service = UserService(db=self.db)
        user = user_service.get_by_email(login_obj.email)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"default": "Invalid email or password"}  # 👈 structured error
            )

        password_hasher = PasswordHasher()
        user_pass = user.get_active_password()
        if not password_hasher.verify_password(login_obj.password, user_pass.password_hash, user_pass.salt):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"default": "Invalid email or password"}  # 👈 structured error
            )
        return user

    def register_session(self, user_id: int, device_id: str) -> AuthSession:
        session = AuthSession(
            user_id=user_id,
            device_id=device_id,
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session
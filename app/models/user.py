from sqlalchemy import Column, String, Boolean, BigInteger, Enum as SQLEnum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
import uuid
from sqlalchemy.inspection import inspect
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.models.session import EmailVerificationSession
from app.utils import current_millis
from app.types import UserRole, Status, DeviceType, DevicePlatform, BrowserType, VerificationStatus


# -------------------- User Model -------------------- #
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    username = Column(String, unique=True, nullable=False, index=True)

    role = Column(
        SQLEnum(UserRole, name="user_role", create_type=False),
        nullable=False, default=UserRole.USER
    )
    status = Column(
        SQLEnum(Status, name="user_status", create_type=False),
        nullable=False,
        default=Status.ACTIVE
    )

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    emails = relationship("Email", back_populates="user")

    passwords = relationship("Password", back_populates="user")
    sessions = relationship("Session", back_populates="user")
    info = relationship("UserInfo", back_populates="user",uselist=False)
    def get_active_email(self) -> 'Email | None':
        return next(
            (email for email in self.emails if email.status == Status.ACTIVE),
            None
        )

    def get_active_password(self) -> 'Password | None':
        return next(
            (password for password in self.passwords if password.status == Status.ACTIVE),
            None
        )

    def as_dict(self):
        # Optional user info
        info = self.info
        first_name = info.first_name if info else None
        last_name = info.last_name if info else None

        profile = info.profile_media if info and info.profile_media else None

        return {
            "id": str(self.id),
            "username": self.username,
            "role": self.role.value if self.role else None,
            "status": self.status.value if self.status else None,
            "email": self.get_active_email().as_dict(),
            "first_name": first_name,
            "last_name": last_name,
            "profile": f"/api/v1/cdn/image/{profile.id}",
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


# -------------------- Password Model -------------------- #
class Password(Base):
    __tablename__ = "passwords"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(ForeignKey(User.id), nullable=False)
    password_hash = Column(String, nullable=False)
    salt = Column(String, nullable=False)
    status = Column(
        SQLEnum(Status, name="password_status", create_type=False),
        nullable=False,
        default=Status.ACTIVE
    )

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    user = relationship("User", back_populates="passwords")


class Email(Base):
    __tablename__ = "emails"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(ForeignKey(User.id), nullable=False)
    address = Column(String, nullable=False)
    status = Column(
        SQLEnum(Status, name="email_status", create_type=False),
        default=Status.ACTIVE
    )

    user = relationship("User", back_populates="emails")
    verifications = relationship("EmailVerificationSession", back_populates="email")

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    def verification(self) -> EmailVerificationSession | bool:
        if not self.verifications:
            return False

        return next(
            (v for v in self.verifications if v.status == VerificationStatus.VERIFIED),
            False,
        )

    def as_dict(self):
        return {
            "address": self.address,
            "status": self.status,
            "verification_status": self.verification(),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class UserInfo(Base):
    __tablename__ = "user_info"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(ForeignKey(User.id), nullable=False)

    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)

    date_of_birth = Column(BigInteger, nullable=True)
    status = Column(
        SQLEnum(Status, name="info_status", create_type=False),
        default=Status.ACTIVE
    )

    profile = Column(UUID(as_uuid=True), ForeignKey('media.id'), nullable=True)  # Add ForeignKey


    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    user = relationship("User", back_populates="info")
    profile_media = relationship("Media", backref="user_info", uselist=False)


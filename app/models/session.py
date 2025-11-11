from sqlalchemy.dialects.postgresql import UUID
import uuid
from sqlalchemy import Column, String, BigInteger, Enum as SQLEnum, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.types import DeviceType, DevicePlatform, BrowserType, Status, VerificationStatus
from app.utils import current_millis


# -------------------- Session Model -------------------- #
class Session(Base):
    __tablename__ = 'sessions'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    user_id = Column(ForeignKey('users.id'), nullable=False)
    device_id = Column(ForeignKey('devices.id'), nullable=False)

    status = Column(
        SQLEnum(Status, name="session_status", create_type=False),
        nullable=False,
        default=Status.ACTIVE
    )

    last_login = Column(BigInteger, nullable=False, default=current_millis)
    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    user = relationship("User", back_populates="sessions")
    device = relationship("Device", back_populates="sessions")


class EmailVerificationSession(Base):
    __tablename__ = 'email_verification_sessions'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    user_id = Column(ForeignKey('users.id'), nullable=False)
    device_id = Column(ForeignKey('devices.id'), nullable=False)
    email_id = Column(ForeignKey('emails.id'), nullable=False)

    token = Column(String, nullable=False)
    salt = Column(String, nullable=False)

    status = Column(
        SQLEnum(VerificationStatus, name="email_verification_sessions_status", create_type=False),
        nullable=False,
        default=VerificationStatus.PENDING
    )

    last_attempt = Column(BigInteger, nullable=False, default=current_millis)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    email = relationship("Email", back_populates="verifications")
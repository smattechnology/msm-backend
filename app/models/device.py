from sqlalchemy import Column, String, BigInteger, Enum as SQLEnum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from app.db.base import Base
from app.types import DeviceType, DevicePlatform, BrowserType
from app.utils import current_millis


# -------------------- Device Model -------------------- #
class Device(Base):
    __tablename__ = "devices"

    id = Column(String, primary_key=True, index=True, unique=True)

    device_type = Column(
        SQLEnum(DeviceType, name="device_type", create_type=False),
        nullable=False
    )
    platform = Column(
        SQLEnum(DevicePlatform, name="device_platform", create_type=False),
        nullable=False
    )
    browser = Column(
        SQLEnum(BrowserType, name="browser_type", create_type=False),
        nullable=True
    )

    user_agent = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    screen_resolution = Column(String, nullable=True)
    timezone = Column(String, nullable=True)
    language = Column(String, nullable=True)
    fingerprint = Column(String, nullable=True)
    os_version = Column(String, nullable=True)
    app_version = Column(String, nullable=True)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

    sessions = relationship("Session", back_populates="device")

    def isBrowserPlatform(self) -> bool:
        return self.browser in {
            BrowserType.CHROME,
            BrowserType.SAFARI,
            BrowserType.EDGE,
            BrowserType.FIREFOX,
        }

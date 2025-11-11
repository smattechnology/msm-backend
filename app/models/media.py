import uuid

from sqlalchemy import Column, UUID, String, BigInteger

from app.db.base import Base
from app.utils import current_millis


class Media(Base):
    __tablename__ = "media"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)

    filename = Column(String, nullable=False)
    filetype = Column(String, nullable=False)
    extension = Column(String, nullable=False)

    path = Column(String, nullable=False)
    thumbnail = Column(String, nullable=False)

    created_at = Column(BigInteger, nullable=False, default=current_millis)
    updated_at = Column(BigInteger, nullable=False, default=current_millis, onupdate=current_millis)

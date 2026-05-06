from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


class Notification(Base):
    __tablename__ = 'notifications'

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True
    )
    user_id = Column(
        Integer,
        ForeignKey('users.id'),
        nullable=False
    )
    message = Column(
        String,
        nullable=False
    )
    is_read = Column(
        Boolean,
        nullable=False,
        default=False
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.now(timezone.utc)
    )

    user = relationship('User', back_populates='notifications')

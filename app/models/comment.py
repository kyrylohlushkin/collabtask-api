from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


class Comment(Base):
    __tablename__ = 'comments'

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )
    content = Column(
        String,
        nullable=False
    )
    task_id = Column(
        Integer,
        ForeignKey('tasks.id'),
        nullable=False,
        index=True
    )
    user_id = Column(
        Integer,
        ForeignKey('users.id'),
        nullable=False,
        index=True
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.now(timezone.utc)
    )
    task = relationship('Task', back_populates='comments')
    user = relationship('User', back_populates='comments')

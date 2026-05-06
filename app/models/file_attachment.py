from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from app.core.database import Base


class FileAttachment(Base):
    __tablename__ = "file_attachments"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )
    filename = Column(
        String,
        nullable=False
    )
    file_path = Column(
        String,
        nullable=False
    )

    task_id = Column(
        Integer,
        ForeignKey("tasks.id"),
        nullable=False,
        index=True
    )
    uploaded_by_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime,
        default=datetime.now(timezone.utc),
        nullable=False
    )

    task = relationship("Task", back_populates="files")
    uploaded_by = relationship("User", back_populates="uploaded_files")

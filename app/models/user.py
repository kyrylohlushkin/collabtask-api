from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True
    )
    username = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )
    email = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )
    hashed_password = Column(
        String,
        nullable=False
    )
    created_at = Column(
        DateTime,
        default=datetime.now(timezone.utc),
        nullable=False
    )

    owned_projects = relationship('Project', back_populates='owner')
    memberships = relationship("Membership", back_populates="user")
    created_tasks = relationship("Task", foreign_keys="Task.creator_id", back_populates="creator")

    assigned_tasks = relationship("Task", foreign_keys="Task.assignee_id", back_populates="assignee")
    comments = relationship('Comment', back_populates='user')
    notifications = relationship('Notification', back_populates='user')
    uploaded_files = relationship("FileAttachment", back_populates="uploaded_by")
    audit_logs = relationship("AuditLog", back_populates="user")

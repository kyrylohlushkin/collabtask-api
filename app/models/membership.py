from sqlalchemy import Column, Integer, DateTime, ForeignKey, Enum
from datetime import datetime, timezone
from enum import Enum as PyEnum
from sqlalchemy.orm import relationship

from app.core.database import Base


class ProjectRole(str, PyEnum):
    owner = 'owner'
    admin = 'admin'
    member = 'member'


class Membership(Base):
    __tablename__ = "memberships"

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        primary_key=True,
        nullable=False,
        index=True
    )
    project_id = Column(
        Integer,
        ForeignKey("projects.id"),
        primary_key=True,
        nullable=False,
        index=True
    )
    role = Column(
        Enum(ProjectRole),
        nullable=False,
        index=True
    )
    joined_at = Column(
        DateTime,
        nullable=False,
        default=datetime.now(timezone.utc)
    )

    project = relationship("Project", back_populates="memberships")
    user = relationship("User", back_populates="memberships")

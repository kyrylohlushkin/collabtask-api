from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from datetime import datetime, timezone

from app.core.database import Base


class Project(Base):
    __tablename__ = 'projects'

    id = Column(
        Integer,
        primary_key=True,
        nullable=False,
        autoincrement=True,
        index=True
    )
    name = Column(
        String,
        nullable=False,
        unique=True,
        index=True
    )
    description = Column(
        String,
        nullable=False
    )
    owner_id = Column(
        Integer,
        ForeignKey('users.id'),
        nullable=False
    )
    created_at = Column(
        DateTime,
        default=datetime.now(timezone.utc),
        nullable=False
    )

    owner = relationship('User', back_populates='owned_projects')
    memberships = relationship("Membership", back_populates="project", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")

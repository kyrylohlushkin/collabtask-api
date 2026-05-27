from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Float
from sqlalchemy.orm import relationship
from enum import Enum as PyEnum
from datetime import datetime, timezone

from app.core.database import Base


class TaskStatus(str, PyEnum):
    todo = 'todo'
    in_progress = 'in_progress'
    done = 'done'


class TaskPriority(str, PyEnum):
    low = 'low'
    medium = 'medium'
    high = 'high'


class Task(Base):
    __tablename__ = 'tasks'

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
        index=True
    )
    title = Column(
        String,
        nullable=False,
        index=True
    )
    description = Column(
        String,
        nullable=True
    )
    status = Column(
        Enum(TaskStatus),
        nullable=False,
        index=True
    )
    priority = Column(
        Enum(TaskPriority),
        nullable=False,
        index=True
    )
    deadline = Column(
        DateTime,
        index=True
    )
    project_id = Column(
        Integer,
        ForeignKey('projects.id'),
        nullable=False
    )
    creator_id = Column(
        Integer,
        ForeignKey('users.id'),
        nullable=False
    )
    assignee_id = Column(
        Integer,
        ForeignKey('users.id'),
        nullable=True
    )
    created_at = Column(
        DateTime,
        default=datetime.now(timezone.utc),
        nullable=False
    )
    updated_at = Column(
        DateTime,
        default=datetime.now(timezone.utc),
        onupdate=datetime.now(timezone.utc),
        nullable=True
    )
    estimated_hours = Column(
        Float,
        nullable=False,
        default=0.0
    )
    actual_hours = Column(
        Float,
        nullable=True
    )
    time_optimistic = Column(
        Float
    )
    time_realistic = Column(
        Float
    )
    time_pessimistic = Column(
        Float
    )

    parent_dependencies = relationship("TaskDependency", foreign_keys="[TaskDependency.parent_task_id]", back_populates="parent_task", cascade="all, delete-orphan")
    child_dependencies = relationship("TaskDependency", foreign_keys="[TaskDependency.child_task_id]", back_populates="child_task", cascade="all, delete-orphan")
    project = relationship('Project', back_populates='tasks')
    creator = relationship('User', foreign_keys=[creator_id], back_populates='created_tasks')
    assignee = relationship('User', foreign_keys=[assignee_id], back_populates='assigned_tasks')
    comments = relationship('Comment', back_populates='task', cascade="all, delete-orphan")
    files = relationship("FileAttachment", back_populates="task", cascade="all, delete-orphan")

from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class TaskDependency(Base):
    __tablename__ = "task_dependencies"

    parent_task_id = Column(
        Integer,
        ForeignKey("tasks.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False
    )
    child_task_id = Column(
        Integer,
        ForeignKey("tasks.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False
    )

    parent_task = relationship("Task", foreign_keys=[parent_task_id], back_populates="parent_dependencies")
    child_task = relationship("Task", foreign_keys=[child_task_id], back_populates="child_dependencies")

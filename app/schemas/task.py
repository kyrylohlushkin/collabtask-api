from pydantic import BaseModel, ConfigDict
from app.models.task import TaskStatus, TaskPriority
from datetime import datetime


class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    status: TaskStatus
    priority: TaskPriority
    deadline: datetime | None = None
    assignee_id: int | None = None


class TaskUpdate(BaseModel):
    title: str
    description: str | None = None
    status: TaskStatus
    priority: TaskPriority
    deadline: datetime | None = None
    assignee_id: int | None = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    deadline: datetime | None
    project_id: int
    creator_id: int
    assignee_id: int | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

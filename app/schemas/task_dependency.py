from pydantic import BaseModel


class TaskDependencyResponse(BaseModel):
    parent_task_id: int
    child_task_id: int

    class Config:
        from_attributes = True

from pydantic import BaseModel, ConfigDict
from app.models.membership import ProjectRole
from datetime import datetime


class MembershipResponse(BaseModel):
    user_id: int
    project_id: int
    role: ProjectRole
    joined_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MemberAdd(BaseModel):
    user_id: int
    role: ProjectRole



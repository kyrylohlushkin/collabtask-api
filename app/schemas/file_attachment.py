from datetime import datetime
from pydantic import BaseModel, ConfigDict


class FileAttachmentResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    task_id: int
    uploaded_by_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

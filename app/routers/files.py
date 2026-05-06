from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
import shutil
import os
import uuid

from app.core.database import get_db
from app.models.user import User
from app.models.task import Task
from app.models.file_attachment import FileAttachment
from app.models.membership import Membership
from app.schemas.file_attachment import FileAttachmentResponse
from app.dependencies.rbac import get_current_user, get_project_membership

router = APIRouter(prefix="/projects", tags=["files"])


@router.post(
     '/{project_id}/tasks/{task_id}/files',
    response_model=FileAttachmentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_file(
        project_id: int,
        task_id: int,
        file: UploadFile = File(...),
        current_user: User = Depends(get_current_user),
        membership: Membership = Depends(get_project_membership),
        db: Session = Depends(get_db)
):
    db_task = db.query(Task).filter(
        Task.project_id == project_id,
        Task.id == task_id
    ).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found.")

    os.makedirs('uploads', exist_ok=True)
    unique_filename = f"{uuid.uuid4()}_{file.filename}"
    file_location = f"uploads/{unique_filename}"

    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    attachment = FileAttachment(
        filename=file.filename,
        file_path=file_location,
        task_id=task_id,
        uploaded_by_id=current_user.id
    )

    db.add(attachment)
    db.commit()
    db.refresh(attachment)

    return attachment


@router.get(
    '/{project_id}/tasks/{task_id}/files',
    response_model=list[FileAttachmentResponse],
    status_code=status.HTTP_200_OK
)
def get_files(
        project_id: int,
        task_id: int,
        membership: Membership = Depends(get_project_membership),
        db: Session = Depends(get_db)
):
    db_task = db.query(Task).filter(
        Task.project_id == project_id,
        Task.id == task_id
    ).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found.")

    files = db.query(FileAttachment).filter(
        FileAttachment.task_id == task_id
    ).all()

    return files


@router.delete(
    '/{project_id}/tasks/{task_id}/files/{file_id}',
    status_code=status.HTTP_200_OK
)
def delete_file(
        project_id: int,
        task_id: int,
        file_id: int,
        membership: Membership = Depends(get_project_membership),
        db: Session = Depends(get_db)
):
    db_task = db.query(Task).filter(
        Task.project_id == project_id,
        Task.id == task_id
    ).first()
    if not db_task:
        raise HTTPException(status_code=404, detail='Task not found.')

    db_file = db.query(FileAttachment).filter(
        FileAttachment.id == file_id
    ).first()
    if not db_file:
        raise HTTPException(status_code=404, detail='File not found.')
    if db_file.task_id != task_id:
        raise HTTPException(status_code=403, detail='Not allowed.')

    if os.path.exists(db_file.file_path):
        os.remove(db_file.file_path)

    db.delete(db_file)
    db.commit()

    return {'message': 'File deleted'}

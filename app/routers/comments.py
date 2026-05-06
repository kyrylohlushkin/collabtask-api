from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.comment import Comment
from app.models.membership import Membership
from app.models.notification import Notification
from app.models.task import Task
from app.models.user import User

from app.schemas.comment import CommentResponse, CommentCreate
from app.dependencies.rbac import get_current_user, get_project_membership, require_project_owner

router = APIRouter()


@router.post(
    "/projects/{project_id}/tasks/{task_id}/comments",
    response_model=CommentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_comment(
        project_id: int,
        task_id: int,
        comment: CommentCreate,
        current_user: User = Depends(get_current_user),
        membership: Membership = Depends(get_project_membership),
        db: Session = Depends(get_db)
):
    db_task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    new_comment = Comment(
        content=comment.content,
        task_id=task_id,
        user_id=current_user.id
    )

    db.add(new_comment)

    recipients = set()

    if db_task.creator_id != current_user.id:
        recipients.add(db_task.creator_id)

    if db_task.assignee_id and db_task.assignee_id != current_user.id:
        recipients.add(db_task.assignee_id)

    for user_id in recipients:
        notification = Notification(
            user_id=user_id,
            message=f"New comment on task: {db_task.title}"
        )
        db.add(notification)

    db.commit()
    db.refresh(new_comment)
    return new_comment


@router.get(
    "/projects/{project_id}/tasks/{task_id}/comments",
    response_model=list[CommentResponse],
    status_code=status.HTTP_200_OK
)
def get_comments(
        project_id: int,
        task_id: int,
        limit: int = 10,
        offset: int = 0,
        membership: Membership = Depends(get_project_membership),
        db: Session = Depends(get_db)
):
    db_task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()

    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    comments = db.query(Comment).filter(
        Comment.task_id == task_id
    ).limit(limit).offset(offset).all()

    return comments


@router.delete(
    "/projects/{project_id}/tasks/{task_id}/comments/{comment_id}",
    status_code=status.HTTP_200_OK
)
def delete_comment(
        project_id: int,
        task_id: int,
        comment_id: int,
        membership: Membership = Depends(get_project_membership),
        db: Session = Depends(get_db)
):
    db_task = db.query(Task).filter(
        Task.id == task_id,
        Task.project_id == project_id
    ).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found.")

    db_comment = db.query(Comment).filter(
        Comment.id == comment_id,
        Comment.task_id == task_id
    ).first()
    if not db_comment:
        raise HTTPException(status_code=404, detail="Comment not found.")

    db.delete(db_comment)
    db.commit()

    return {"message": "Comment deleted"}

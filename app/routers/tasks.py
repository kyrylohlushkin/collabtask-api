from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.models.task import Task
from app.models.audit_log import AuditLog
from app.models.notification import Notification
from app.models.membership import Membership
from app.models.task_dependency import TaskDependency

from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, TaskPriority, TaskStatus
from app.dependencies.rbac import get_current_user, get_project_membership


router = APIRouter(prefix="/projects", tags=["tasks"])


@router.post('/{project_id}/tasks', response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
        project_id: int,
        task: TaskCreate,
        membership: Membership = Depends(get_project_membership),
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    if task.assignee_id is not None:
        assignee_membership = db.query(Membership).filter(
            Membership.user_id == task.assignee_id,
            Membership.project_id == project_id
        ).first()

        if not assignee_membership:
            raise HTTPException(status_code=400, detail='Assignee is not a project member')

    new_task = Task(
        title=task.title,
        description=task.description,
        status=task.status,
        priority=task.priority,
        deadline=task.deadline,
        project_id=project_id,
        creator_id=current_user.id,
        assignee_id=task.assignee_id
    )

    db.add(new_task)
    db.flush()

    audit_log = AuditLog(
        user_id=current_user.id,
        action="create",
        entity_type="task",
        entity_id=new_task.id
    )

    db.add(audit_log)

    if task.assignee_id is not None and task.assignee_id != current_user.id:
        notification = Notification(
            user_id=task.assignee_id,
            message=f"You have been assigned to a task: {task.title}"
        )
        db.add(notification)

    db.commit()
    db.refresh(new_task)

    return new_task


@router.get('/{project_id}/tasks', response_model=list[TaskResponse], status_code=status.HTTP_200_OK)
def get_tasks(
        project_id: int,
        status: TaskStatus | None = None,
        priority: TaskPriority | None = None,
        assignee_id: int | None = None,
        limit: int = 10,
        offset: int = 0,
        sort_by: str | None = None,
        membership: Membership = Depends(get_project_membership),
        db: Session = Depends(get_db)
):
    query = db.query(Task).filter(Task.project_id == project_id)

    if status:
        query = query.filter(Task.status == status)
    if priority:
        query = query.filter(Task.priority == priority)
    if assignee_id is not None:
        query = query.filter(Task.assignee_id == assignee_id)

    if sort_by:
        if sort_by == 'created_at':
            query = query.order_by(Task.created_at)
        elif sort_by == 'deadline':
            query = query.order_by(Task.deadline)
        elif sort_by == 'priority':
            query = query.order_by(Task.priority)
        elif sort_by == 'status':
            query = query.order_by(Task.status)
        else:
            raise HTTPException(status_code=400, detail='Invalid sort field.')

    tasks = query.limit(limit).offset(offset).all()
    return tasks


@router.get('/{project_id}/tasks/{task_id}', response_model=TaskResponse, status_code=status.HTTP_200_OK)
def get_task(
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
        raise HTTPException(status_code=404, detail='Task not found.')

    return db_task


@router.put('/{project_id}/tasks/{task_id}', response_model=TaskResponse, status_code=status.HTTP_200_OK)
def update_task(
        project_id: int,
        task_id: int,
        task: TaskUpdate,
        current_user: User = Depends(get_current_user),
        membership: Membership = Depends(get_project_membership),
        db: Session = Depends(get_db)
):
    db_task = db.query(Task).filter(
        Task.project_id == project_id,
        Task.id == task_id
    ).first()
    if not db_task:
        raise HTTPException(status_code=404, detail='Task not found.')

    if task.assignee_id is not None:
        assignee_membership = db.query(Membership).filter(
            Membership.user_id == task.assignee_id,
            Membership.project_id == project_id
        ).first()

        if not assignee_membership:
            raise HTTPException(status_code=400, detail="Assignee is not a project member.")

    db_task.title = task.title
    db_task.description = task.description
    db_task.status = task.status
    db_task.priority = task.priority
    db_task.deadline = task.deadline
    db_task.assignee_id = task.assignee_id

    audit_log = AuditLog(
        user_id=current_user.id,
        action="update",
        entity_type="task",
        entity_id=db_task.id
    )

    db.add(audit_log)

    db.commit()
    db.refresh(db_task)

    return db_task


@router.delete('/{project_id}/tasks/{task_id}', status_code=status.HTTP_200_OK)
def delete_task(
        project_id: int,
        task_id: int,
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

    deleted_task_id = db_task.id

    db.delete(db_task)

    audit_log = AuditLog(
        user_id=current_user.id,
        action="delete",
        entity_type="task",
        entity_id=deleted_task_id
    )

    db.add(audit_log)
    db.commit()

    return {"message": "Task deleted."}


@router.post("/{project_id}/tasks/{parent_task_id}/dependencies/{child_task_id}")
def create_task_dependency(
        project_id: int,
        parent_task_id: int,
        child_task_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    parent_task = db.query(Task).filter(
        Task.id == parent_task_id,
        Task.project_id == project_id
    ).first()

    child_task = db.query(Task).filter(
        Task.id == child_task_id,
        Task.project_id == project_id
    ).first()

    if not parent_task:
        raise HTTPException(
            status_code=404,
            detail="Parent task not found"
        )

    if not child_task:
        raise HTTPException(
            status_code=404,
            detail="Child task not found"
        )
    existing = db.query(TaskDependency).filter(
        TaskDependency.parent_task_id == parent_task_id,
        TaskDependency.child_task_id == child_task_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Dependency already exists"
        )
    dependency = TaskDependency(
        parent_task_id=parent_task_id,
        child_task_id=child_task_id
    )

    db.add(dependency)
    db.commit()

    return {
        "message": "Dependency created",
        "parent_task_id": parent_task_id,
        "child_task_id": child_task_id
    }


@router.get("/{project_id}/dependencies")
def get_project_dependencies(
        project_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    deps = (
        db.query(TaskDependency)
        .join(Task, Task.id == TaskDependency.parent_task_id)
        .filter(Task.project_id == project_id).all()
    )
    return deps

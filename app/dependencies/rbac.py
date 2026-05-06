from fastapi import HTTPException, Depends
from sqlalchemy.orm import Session

from app.models.membership import Membership
from app.models.project import Project
from app.models.user import User
from app.core.database import get_db
from app.dependencies.auth import get_current_username
from app.models.membership import ProjectRole


def get_current_user(
        username: str = Depends(get_current_username),
        db: Session = Depends(get_db)
):
    """
    Resolves the username from the token into a full User model instance.
    """
    db_user = db.query(User).filter(User.username == username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found.")

    return db_user


def get_project_membership(
        project_id: int,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    Validates project existence and confirms the user has an active membership.
    """
    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail="Project not found.")

    membership = db.query(Membership).filter(
        Membership.user_id == current_user.id,
        Membership.project_id == project_id
    ).first()

    if not membership:
        raise HTTPException(status_code=403, detail="Not allowed")

    return membership


def require_project_owner(
        membership: Membership = Depends(get_project_membership)
):
    """
    Strict RBAC check to ensure the user holds the 'owner' role for the project.
    """
    if membership.role != ProjectRole.owner:
        raise HTTPException(status_code=403, detail="Not allowed.")

    return membership

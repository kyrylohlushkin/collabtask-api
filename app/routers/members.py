from fastapi import Depends, HTTPException, status, APIRouter
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.project import Project
from app.models.user import User
from app.models.membership import Membership, ProjectRole
from app.schemas.membership import MembershipResponse, MemberAdd
from app.dependencies.rbac import require_project_owner

from app.dependencies.auth import get_current_username

router = APIRouter(prefix="/projects", tags=["members"])


@router.post('/{project_id}/members', response_model=MembershipResponse, status_code=status.HTTP_201_CREATED)
def create_member(
        project_id: int,
        member: MemberAdd,
        owner_membership: Membership = Depends(require_project_owner),
        db: Session = Depends(get_db)
):
    new_user = db.query(User).filter(User.id == member.user_id).first()
    if not new_user:
        raise HTTPException(status_code=404, detail='User not found.')

    existing = db.query(Membership).filter(Membership.user_id == member.user_id, Membership.project_id == project_id).first()
    if existing:
        raise HTTPException(status_code=400, detail='User already in project.')

    new_member = Membership(
        user_id=member.user_id,
        project_id=project_id,
        role=member.role
    )

    db.add(new_member)
    db.commit()
    db.refresh(new_member)

    return new_member


@router.get('/{project_id}/members', response_model=list[MembershipResponse], status_code=status.HTTP_200_OK)
def get_members(
        project_id: int,
        current_username: str = Depends(get_current_username),
        db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.username == current_username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail='Invalid credentials.')

    db_project = db.query(Project).filter(Project.id == project_id).first()
    if not db_project:
        raise HTTPException(status_code=404, detail='Project not found.')

    db_membership = db.query(Membership).filter(Membership.user_id == db_user.id, Membership.project_id == project_id).first()
    if not db_membership:
        raise HTTPException(status_code=403, detail='Not allowed.')

    members = db.query(Membership).filter(Membership.project_id == project_id).all()

    return members


@router.delete('/{project_id}/members/{user_id}', status_code=status.HTTP_200_OK)
def delete_member(
        project_id: int,
        user_id: int,
        owner_membership: Membership = Depends(require_project_owner),
        db: Session = Depends(get_db)
):
    del_membership = db.query(Membership).filter(Membership.user_id == user_id, Membership.project_id == project_id).first()
    if not del_membership:
        raise HTTPException(status_code=404, detail='Member not found.')
    if del_membership.role == ProjectRole.owner:
        raise HTTPException(status_code=403, detail='Cannot remove owner.')

    db.delete(del_membership)
    db.commit()

    return {'message': 'Member deleted.'}

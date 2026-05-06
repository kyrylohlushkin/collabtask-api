from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.project import Project
from app.models.user import User
from app.models.membership import Membership, ProjectRole
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse

from app.dependencies.auth import get_current_username


router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)


@router.post('/', response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
        project: ProjectCreate,
        current_username: str = Depends(get_current_username),
        db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.username == current_username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Invalid credentials.")

    new_project = Project(
        name=project.name,
        description=project.description,
        owner_id=db_user.id
    )

    db.add(new_project)
    db.commit()
    db.refresh(new_project)

    membership = Membership(
        user_id=db_user.id,
        project_id=new_project.id,
        role=ProjectRole.owner
    )

    db.add(membership)
    db.commit()

    return new_project


@router.get('/my', response_model=list[ProjectResponse], status_code=status.HTTP_200_OK)
def get_my_projects(
        current_username: str = Depends(get_current_username),
        limit: int = 10,
        offset: int = 0,
        db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.username == current_username).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="Invalid credentials.")

    projects = (
        db.query(Project)
        .join(Membership, Membership.project_id == Project.id)
        .filter(Membership.user_id == db_user.id)
        .limit(limit)
        .offset(offset)
        .all()
    )

    return projects


@router.get('/{project_id}', response_model=ProjectResponse, status_code=status.HTTP_200_OK)
def get_project(
        project_id: int,
        current_username: str = Depends(get_current_username),
        db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.username == current_username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail='Invalid credentials.')

    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail='Project not found.')

    if project.owner_id != db_user.id:
        raise HTTPException(status_code=403, detail='Not allowed.')

    return project


@router.put('/{project_id}', response_model=ProjectResponse, status_code=status.HTTP_200_OK)
def update_project(
        project_id: int,
        project_upd: ProjectUpdate,
        current_username: str = Depends(get_current_username),
        db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.username == current_username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail='Invalid credentials.')

    project_data = db.query(Project).filter(Project.id == project_id).first()
    if not project_data:
        raise HTTPException(status_code=404, detail='Project not found.')

    if project_data.owner_id != db_user.id:
        raise HTTPException(status_code=403, detail='Not allowed.')

    project_data.name = project_upd.name
    project_data.description = project_upd.description

    db.commit()
    db.refresh(project_data)

    return project_data


@router.delete('/{project_id}', status_code=status.HTTP_200_OK)
def delete_project(
        project_id: int,
        current_username: str = Depends(get_current_username),
        db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.username == current_username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail='Invalid credentials.')

    project_data = db.query(Project).filter(Project.id == project_id).first()
    if not project_data:
        raise HTTPException(status_code=404, detail='Project not found.')

    if db_user.id != project_data.owner_id:
        raise HTTPException(status_code=403, detail='Not allowed.')

    db.delete(project_data)
    db.commit()

    return {'message': 'Project deleted.'}




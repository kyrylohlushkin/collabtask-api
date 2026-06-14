from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.services.project_analytics_service import analyze_project

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/projects/{project_id}/", status_code=status.HTTP_200_OK)
def get_project_analytics(
        project_id: int,
        db: Session = Depends(get_db)
):
    result = analyze_project(db=db, project_id=project_id)
    return result

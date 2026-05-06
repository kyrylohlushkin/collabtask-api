from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User
from app.models.audit_log import AuditLog
from app.schemas.audit_log import AuditLogResponse
from app.dependencies.rbac import get_current_user


router = APIRouter(prefix="/audit-logs", tags=["audit logs"])


@router.get("/my", response_model=list[AuditLogResponse], status_code=status.HTTP_200_OK)
def get_my_audit_logs(
        limit: int = 10,
        offset: int = 0,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    logs = db.query(AuditLog).filter(
        AuditLog.user_id == current_user.id
    ).limit(limit).offset(offset).all()

    return logs
from fastapi import FastAPI
from app.models import user, project, membership, task, comment, notification, file_attachment, audit_log, task_dependency
from app.routers import auth, projects, members, tasks, comments, notifications, files, audit_logs, pert

from app.core.config import settings

# Initialize FastAPI app with centralized configuration
app = FastAPI(title=settings.PROJECT_NAME)

# Register API modules
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(members.router)
app.include_router(tasks.router)
app.include_router(comments.router)
app.include_router(notifications.router)
app.include_router(files.router)
app.include_router(audit_logs.router)
app.include_router(pert.router)


@app.get('/')
def root():
    return {'message': 'CollabTask is running'}


@app.get("/health")
def health():
    """
    Liveness probe for orchestration tools (Docker).
    """
    return {"status": "ok"}

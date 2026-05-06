from fastapi import FastAPI
from app.models import user, project, membership, task, comment, notification, file_attachment, audit_log
from app.routers import auth, projects, members, tasks, comments, notifications, files, audit_logs

from app.core.config import settings

app = FastAPI(title=settings.PROJECT_NAME)

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(members.router)
app.include_router(tasks.router)
app.include_router(comments.router)
app.include_router(notifications.router)
app.include_router(files.router)
app.include_router(audit_logs.router)


@app.get('/')
def root():
    return {'message': 'CollabTask is running'}


@app.get("/health")
def health():
    return {"status": "ok"}

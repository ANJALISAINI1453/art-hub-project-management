from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.task import Task, TaskStatus

router=APIRouter(prefix="/api/dashboard",tags=["Dashboard"])

@router.get("/stats")
def stats(db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    projects=db.scalars(select(Project).join(ProjectMember).where(ProjectMember.user_id==user.id)).all()
    pids=[p.id for p in projects]
    total_tasks=db.scalar(select(func.count(Task.id)).where(Task.project_id.in_(pids))) if pids else 0
    completed=db.scalar(select(func.count(Task.id)).where(Task.project_id.in_(pids),Task.status==TaskStatus.COMPLETED)) if pids else 0
    active=sum(any(t.status != TaskStatus.COMPLETED for t in p.tasks) for p in projects)
    return {"success":True,"message":"Dashboard statistics","data":{"total_projects":len(projects),"active_projects":active,"total_tasks":total_tasks or 0,"completed_tasks":completed or 0,"pending_tasks":(total_tasks or 0)-(completed or 0)}}

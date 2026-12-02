from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session, selectinload
from fastapi import HTTPException
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate
from app.authorization.policy_engine import authorize, Action

def create_task(db: Session, user: User, project_id: int, data: TaskCreate):
    project = db.scalar(select(Project).options(selectinload(Project.members)).where(Project.id == project_id))
    if not project: raise HTTPException(404, "Project not found")
    authorize(user, Action.CREATE_TASK, project)
    if data.assignee_id:
        member = db.scalar(select(ProjectMember).where(ProjectMember.project_id == project_id, ProjectMember.user_id == data.assignee_id))
        if not member: raise HTTPException(400, "Assignee must be a member of the project")
    task = Task(project_id=project_id, created_by=user.id, **data.model_dump())
    db.add(task); db.commit(); db.refresh(task)
    return task

def list_project_tasks(db: Session, user: User, project_id: int, search=None, status=None, priority=None, page=1, limit=10):
    project = db.scalar(select(Project).options(selectinload(Project.members)).where(Project.id == project_id))
    if not project: raise HTTPException(404, "Project not found")
    authorize(user, Action.VIEW_PROJECT, project)
    q = select(Task).where(Task.project_id == project_id)
    if search:
        q = q.where(or_(Task.title.ilike(f"%{search}%"), Task.description.ilike(f"%{search}%")))
    if status: q = q.where(Task.status == status)
    if priority: q = q.where(Task.priority == priority)
    total = db.scalar(select(func.count()).select_from(q.subquery()))
    items = db.scalars(q.order_by(Task.created_at.desc()).offset((page-1)*limit).limit(limit)).all()
    return {"tasks": items, "page": page, "limit": limit, "total": total or 0, "total_pages": ((total or 0)+limit-1)//limit}

def get_task(db: Session, user: User, task_id: int):
    t = db.scalar(select(Task).options(selectinload(Task.project).selectinload(Project.members)).where(Task.id == task_id))
    if not t: raise HTTPException(404, "Task not found")
    authorize(user, Action.VIEW_PROJECT, t.project)
    return t

def update_task(db: Session, user: User, task_id: int, data: TaskUpdate):
    t = get_task(db, user, task_id)
    authorize(user, Action.UPDATE_TASK, t)
    values = data.model_dump(exclude_unset=True)
    if values.get("assignee_id") is not None:
        member = db.scalar(select(ProjectMember).where(ProjectMember.project_id == t.project_id, ProjectMember.user_id == values["assignee_id"]))
        if not member: raise HTTPException(400, "Assignee must be a member of the project")
    if values.get("status") == TaskStatus.COMPLETED:
        authorize(user, Action.COMPLETE_TASK, t)
    for k,v in values.items(): setattr(t,k,v)
    db.commit(); db.refresh(t)
    return t

def delete_task(db: Session, user: User, task_id: int):
    t = get_task(db, user, task_id)
    authorize(user, Action.DELETE_TASK, t)
    db.delete(t); db.commit()

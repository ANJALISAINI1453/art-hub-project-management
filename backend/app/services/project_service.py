from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from fastapi import HTTPException
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.authorization.policy_engine import authorize, Action

def create_project(db: Session, user: User, data: ProjectCreate):
    p = Project(name=data.name, description=data.description, owner_id=user.id)
    db.add(p); db.flush()
    db.add(ProjectMember(project_id=p.id, user_id=user.id))
    db.commit(); db.refresh(p)
    return p

def list_projects(db: Session, user: User):
    return db.scalars(select(Project).join(ProjectMember).where(ProjectMember.user_id == user.id).order_by(Project.created_at.desc())).all()

def get_project(db: Session, user: User, project_id: int):
    p = db.scalar(select(Project).options(selectinload(Project.members), selectinload(Project.tasks)).where(Project.id == project_id))
    if not p:
        raise HTTPException(404, "Project not found")
    authorize(user, Action.VIEW_PROJECT, p)
    return p

def update_project(db: Session, user: User, project_id: int, data: ProjectUpdate):
    p = get_project(db, user, project_id)
    authorize(user, Action.UPDATE_PROJECT, p)
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    db.commit(); db.refresh(p)
    return p

def delete_project(db: Session, user: User, project_id: int):
    p = get_project(db, user, project_id)
    authorize(user, Action.DELETE_PROJECT, p)
    db.delete(p); db.commit()

def add_member(db: Session, user: User, project_id: int, email: str):
    p = get_project(db, user, project_id)
    authorize(user, Action.MANAGE_MEMBERS, p)
    target = db.scalar(select(User).where(User.email == email.lower()))
    if not target:
        raise HTTPException(404, "User with this email was not found")
    if any(m.user_id == target.id for m in p.members):
        raise HTTPException(409, "User is already a project member")
    db.add(ProjectMember(project_id=p.id, user_id=target.id)); db.commit()
    return target

def remove_member(db: Session, user: User, project_id: int, user_id: int):
    p = get_project(db, user, project_id)
    authorize(user, Action.MANAGE_MEMBERS, p)
    if user_id == p.owner_id:
        raise HTTPException(400, "Project owner cannot be removed")
    m = db.scalar(select(ProjectMember).where(ProjectMember.project_id == project_id, ProjectMember.user_id == user_id))
    if not m:
        raise HTTPException(404, "Membership not found")
    db.delete(m); db.commit()

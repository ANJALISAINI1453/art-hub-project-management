from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.task import TaskStatus, TaskPriority
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.task_service import *

router = APIRouter(tags=["Tasks"])

@router.post("/api/projects/{project_id}/tasks", status_code=201)
def create(project_id:int,data:TaskCreate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return {"success":True,"message":"Task created","data":create_task(db,user,project_id,data)}

@router.get("/api/projects/{project_id}/tasks")
def project_tasks(project_id:int, search:str|None=None, status:TaskStatus|None=None, priority:TaskPriority|None=None, page:int=Query(1,ge=1), limit:int=Query(10,ge=1,le=100), db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    return {"success":True,"message":"Tasks","data":list_project_tasks(db,user,project_id,search,status,priority,page,limit)}

@router.get("/api/tasks")
def all_tasks(search:str|None=None,status:TaskStatus|None=None,priority:TaskPriority|None=None,project_id:int|None=None,page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    # Global task search is constrained by accessible projects.
    from sqlalchemy import select
    from app.models.project_member import ProjectMember
    q=select(Task).join(Project).join(ProjectMember, ProjectMember.project_id==Project.id).where(ProjectMember.user_id==user.id)
    if project_id: q=q.where(Task.project_id==project_id)
    if search: q=q.where((Task.title.ilike(f"%{search}%")) | (Task.description.ilike(f"%{search}%")))
    if status: q=q.where(Task.status==status)
    if priority: q=q.where(Task.priority==priority)
    total=db.scalar(select(func.count()).select_from(q.subquery())) or 0
    items=db.scalars(q.order_by(Task.created_at.desc()).offset((page-1)*limit).limit(limit)).all()
    return {"success":True,"message":"Tasks","data":{"tasks":items,"page":page,"limit":limit,"total":total,"total_pages":(total+limit-1)//limit}}

@router.get("/api/tasks/{task_id}")
def get_one(task_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return {"success":True,"message":"Task details","data":get_task(db,user,task_id)}

@router.put("/api/tasks/{task_id}")
def update(task_id:int,data:TaskUpdate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return {"success":True,"message":"Task updated","data":update_task(db,user,task_id,data)}

@router.patch("/api/tasks/{task_id}")
def patch(task_id:int,data:TaskUpdate,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return {"success":True,"message":"Task updated","data":update_task(db,user,task_id,data)}

@router.delete("/api/tasks/{task_id}",status_code=204)
def delete(task_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    delete_task(db,user,task_id)

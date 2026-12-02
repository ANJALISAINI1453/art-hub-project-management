from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectUpdate, MemberAdd
from app.services.project_service import *
from sqlalchemy import select
from app.models.project_member import ProjectMember

router = APIRouter(prefix="/api/projects", tags=["Projects"])

@router.post("", status_code=201)
def create(data: ProjectCreate, db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    p=create_project(db,user,data); return {"success":True,"message":"Project created","data":p}

@router.get("")
def list_all(db: Session=Depends(get_db), user: User=Depends(get_current_user)):
    return {"success":True,"message":"Projects","data":list_projects(db,user)}

@router.get("/{project_id}")
def get_one(project_id:int, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    return {"success":True,"message":"Project details","data":get_project(db,user,project_id)}

@router.put("/{project_id}")
def update(project_id:int, data:ProjectUpdate, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    return {"success":True,"message":"Project updated","data":update_project(db,user,project_id,data)}

@router.delete("/{project_id}", status_code=204)
def delete(project_id:int, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    delete_project(db,user,project_id)

@router.post("/{project_id}/members", status_code=201)
def add(project_id:int, data:MemberAdd, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    target=add_member(db,user,project_id,data.email.lower())
    return {"success":True,"message":"Member added","data":{"id":target.id,"name":target.name,"email":target.email}}

@router.get("/{project_id}/members")
def members(project_id:int, db:Session=Depends(get_db), user:User=Depends(get_current_user)):
    p=get_project(db,user,project_id)
    rows=db.scalars(select(ProjectMember).where(ProjectMember.project_id==project_id)).all()
    return {"success":True,"message":"Members","data":[{"id":m.id,"user_id":m.user_id,"name":m.user.name,"email":m.user.email,"joined_at":m.joined_at} for m in rows]}

@router.delete("/{project_id}/members/{user_id}", status_code=204)
def remove(project_id:int,user_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    remove_member(db,user,project_id,user_id)

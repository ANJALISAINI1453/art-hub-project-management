from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.models.user import User
from app.schemas.auth import RegisterRequest, LoginRequest
from app.core.security import hash_password, verify_password, create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/register", status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(409, "Email is already registered")
    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password))
    db.add(user); db.commit(); db.refresh(user)
    return {"success": True, "message": "Registration successful", "data": {"id": user.id, "name": user.name, "email": user.email}}

@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password")
    token = create_access_token(user.id)
    return {"success": True, "message": "Login successful", "data": {"access_token": token, "token_type": "bearer", "user": {"id": user.id, "name": user.name, "email": user.email}}}

@router.post("/logout")
def logout():
    return {"success": True, "message": "Logout successful. Remove the access token on the client.", "data": None}

@router.get("/me")
def me(user: User = Depends(get_current_user)):
    return {"success": True, "message": "Current user", "data": {"id": user.id, "name": user.name, "email": user.email}}

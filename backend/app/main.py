import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.exceptions import unhandled_exception_handler
from app.routers import auth, projects, tasks, dashboard

logging.basicConfig(level=logging.INFO)
app=FastAPI(title="ARTH Project Management Platform",version="1.0.0",description="FastAPI + React + PostgreSQL Project Management Platform with centralized PBAC")
app.add_middleware(CORSMiddleware,allow_origins=settings.cors_origins,allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
app.add_exception_handler(Exception,unhandled_exception_handler)
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(dashboard.router)

@app.get("/health")
def health():
    return {"success":True,"message":"API is healthy","data":{"service":"backend"}}

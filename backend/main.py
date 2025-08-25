from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .api import admin, user, client
from .database import engine
from . import models
import os

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Vendor Management System",
    description="A system for managing vendors and users",
    version="1.0.0"
)

# Mount static files and templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(BASE_DIR, "..", "frontend", "static")
templates_dir = os.path.join(BASE_DIR, "..", "frontend", "templates")

app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)

# Include API routers
app.include_router(admin.router)
app.include_router(user.router)
app.include_router(client.router)

# Root endpoint
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Dashboard endpoint
@app.get("/dashboard/{admin_uuid}", response_class=HTMLResponse)
async def dashboard(request: Request, admin_uuid: str):
    return templates.TemplateResponse("dashboard.html", {"request": request, "admin_uuid": admin_uuid})

# Users management endpoint
@app.get("/admin/{admin_uuid}/users", response_class=HTMLResponse)
async def users_management(request: Request, admin_uuid: str):
    return templates.TemplateResponse("users.html", {"request": request, "admin_uuid": admin_uuid})

# User records endpoint
@app.get("/admin/{admin_uuid}/user/{user_id}/records", response_class=HTMLResponse)
async def user_records(request: Request, admin_uuid: str, user_id: int):
    return templates.TemplateResponse("user_records.html", {"request": request, "admin_uuid": admin_uuid, "user_id": user_id})

# Clients management endpoint
@app.get("/admin/{admin_uuid}/clients", response_class=HTMLResponse)
async def clients_management(request: Request, admin_uuid: str):
    return templates.TemplateResponse("clients.html", {"request": request, "admin_uuid": admin_uuid})

# Client records endpoint
@app.get("/admin/{admin_uuid}/client/{client_id}/records", response_class=HTMLResponse)
async def client_records(request: Request, admin_uuid: str, client_id: int):
    return templates.TemplateResponse("client_records.html", {"request": request, "admin_uuid": admin_uuid, "client_id": client_id})

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}
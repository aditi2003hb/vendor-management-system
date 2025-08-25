from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from .. import crud, schemas
from ..database import get_db

router = APIRouter(
    prefix="/admin",
    tags=["admin"]
)

@router.post("/register", response_model=schemas.Admin, status_code=status.HTTP_201_CREATED)
def register_admin(admin: schemas.AdminCreate, db: Session = Depends(get_db)):
    db_admin = crud.get_admin_by_name(db, name=admin.name)
    if db_admin:
        raise HTTPException(
            status_code=400,
            detail="Admin name already registered"
        )
    return crud.create_admin(db=db, admin=admin)

@router.post("/login", response_model=schemas.Admin)
def login_admin(name: str, uuid: str, db: Session = Depends(get_db)):
    db_admin = crud.get_admin_by_name(db, name=name)
    if not db_admin or db_admin.uuid != uuid:
        raise HTTPException(
            status_code=401,
            detail="Invalid admin credentials"
        )
    return db_admin

@router.get("/dashboard/{admin_uuid}", response_model=schemas.Dashboard)
def get_dashboard(admin_uuid: str, db: Session = Depends(get_db)):
    db_admin = crud.get_admin_by_uuid(db, uuid=admin_uuid)
    if not db_admin:
        raise HTTPException(
            status_code=404,
            detail="Admin not found"
        )
    return crud.get_dashboard_data(db, admin_id=db_admin.id)
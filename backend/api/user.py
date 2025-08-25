from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas
from ..database import get_db

router = APIRouter(
    prefix="/admin/{admin_uuid}/user",
    tags=["user"]
)

def get_admin_by_uuid(admin_uuid: str, db: Session):
    admin = crud.get_admin_by_uuid(db, uuid=admin_uuid)
    if not admin:
        raise HTTPException(
            status_code=404,
            detail="Admin not found"
        )
    return admin

@router.post("/add", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def add_user(admin_uuid: str, user: schemas.UserCreate, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    user.admin_id = admin.id
    return crud.create_user(db=db, user=user)

@router.get("/list", response_model=List[schemas.User])
def get_users(admin_uuid: str, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    return crud.get_users_by_admin(db, admin_id=admin.id)

@router.put("/{user_id}/enable", response_model=schemas.User)
def enable_user(admin_uuid: str, user_id: int, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    user = crud.get_user_by_id(db, user_id=user_id)
    if not user or user.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return crud.enable_user(db, user_id=user_id)

@router.put("/{user_id}/disable", response_model=schemas.User)
def disable_user(admin_uuid: str, user_id: int, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    user = crud.get_user_by_id(db, user_id=user_id)
    if not user or user.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return crud.disable_user(db, user_id=user_id)

@router.get("/panel_names", response_model=List)
def get_user_panel_names(admin_uuid: str, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    return crud.get_user_panel_names(db, admin_id=admin.id)

@router.get("/{user_uuid}/records", response_model=List[schemas.UserRecord])
def get_user_records(admin_uuid: str, user_uuid: str, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    user = crud.get_user_by_uuid(db, uuid=user_uuid)
    if not user or user.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return crud.get_user_records(db, user_id=user.id)

@router.post("/{user_id}/add_record", response_model=schemas.UserRecord, status_code=status.HTTP_201_CREATED)
def add_user_record(admin_uuid: str, user_id: int, record: schemas.UserRecordCreate, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    user = crud.get_user_by_id(db, user_id=user_id)
    if not user or user.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    record.user_id = user_id
    return crud.create_user_record(db, record=record)

@router.get("/{user_id}/record_details", response_model=List[schemas.UserRecord])
def get_user_record_details(admin_uuid: str, user_id: int, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    user = crud.get_user_by_id(db, user_id=user_id)
    if not user or user.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return crud.get_user_records(db, user_id=user_id)

@router.get("/{user_id}/calculate_record_details", response_model=schemas.UserCalculation)
def calculate_user_record_details(admin_uuid: str, user_id: int, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    user = crud.get_user_by_id(db, user_id=user_id)
    if not user or user.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    return crud.calculate_user_records(db, user_id=user_id)

@router.get("/final_users_pending_amount", response_model=float)
def get_final_users_pending_amount(admin_uuid: str, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    return crud.get_final_users_pending_amount(db, admin_id=admin.id)
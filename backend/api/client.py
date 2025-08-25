from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas
from ..database import get_db

router = APIRouter(
    prefix="/admin/{admin_uuid}/client",
    tags=["client"]
)

def get_admin_by_uuid(admin_uuid: str, db: Session):
    admin = crud.get_admin_by_uuid(db, uuid=admin_uuid)
    if not admin:
        raise HTTPException(
            status_code=404,
            detail="Admin not found"
        )
    return admin

@router.post("/add", response_model=schemas.Client, status_code=status.HTTP_201_CREATED)
def add_client(admin_uuid: str, client: schemas.ClientCreate, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    client.admin_id = admin.id
    return crud.create_client(db=db, client=client)

@router.get("/list", response_model=List[schemas.Client])
def get_clients(admin_uuid: str, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    return crud.get_clients_by_admin(db, admin_id=admin.id)

@router.post("/{client_id}/add_record", response_model=schemas.ClientRecord, status_code=status.HTTP_201_CREATED)
def add_client_record(admin_uuid: str, client_id: int, record: schemas.ClientRecordCreate, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    client = crud.get_client_by_id(db, client_id=client_id)
    if not client or client.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )
    record.client_id = client_id
    return crud.create_client_record(db, record=record)

@router.put("/{client_id}/update", response_model=schemas.Client)
def update_client(admin_uuid: str, client_id: int, client_update: schemas.ClientUpdate, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    client = crud.get_client_by_id(db, client_id=client_id)
    if not client or client.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )
    return crud.update_client(db, client_id=client_id, client_update=client_update)

@router.get("/{client_id}/record_details", response_model=List[schemas.ClientRecord])
def get_client_record_details(admin_uuid: str, client_id: int, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    client = crud.get_client_by_id(db, client_id=client_id)
    if not client or client.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )
    return crud.get_client_records(db, client_id=client_id)

@router.get("/{client_id}/calculate_record_details", response_model=schemas.ClientCalculation)
def calculate_client_record_details(admin_uuid: str, client_id: int, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    client = crud.get_client_by_id(db, client_id=client_id)
    if not client or client.admin_id != admin.id:
        raise HTTPException(
            status_code=404,
            detail="Client not found"
        )
    return crud.calculate_client_records(db, client_id=client_id)

@router.get("/final_clients_pending_amount", response_model=float)
def get_final_clients_pending_amount(admin_uuid: str, db: Session = Depends(get_db)):
    admin = get_admin_by_uuid(admin_uuid, db)
    return crud.get_final_clients_pending_amount(db, admin_id=admin.id)
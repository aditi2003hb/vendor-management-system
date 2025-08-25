from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from . import models, schemas
from .utils import generate_uuid
from passlib.context import CryptContext
from typing import List, Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Admin CRUD
def get_admin_by_name(db: Session, name: str):
    return db.query(models.Admin).filter(models.Admin.name == name).first()

def get_admin_by_uuid(db: Session, uuid: str):
    return db.query(models.Admin).filter(models.Admin.uuid == uuid).first()

def create_admin(db: Session, admin: schemas.AdminCreate):
    uuid = generate_uuid()
    db_admin = models.Admin(name=admin.name, uuid=uuid)
    db.add(db_admin)
    db.commit()
    db.refresh(db_admin)
    return db_admin

# User CRUD
def get_user_by_uuid(db: Session, uuid: str):
    return db.query(models.User).filter(models.User.uuid == uuid).first()

def get_users_by_admin(db: Session, admin_id: int):
    return db.query(models.User).filter(models.User.admin_id == admin_id).all()

def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def create_user(db: Session, user: schemas.UserCreate):
    uuid = generate_uuid()
    db_user = models.User(
        admin_id=user.admin_id,
        uuid=uuid,
        first_name=user.first_name,
        last_name=user.last_name,
        mobile=user.mobile,
        location=user.location
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_update: schemas.UserUpdate):
    db_user = get_user_by_id(db, user_id)
    if db_user:
        update_data = user_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
    return db_user

def enable_user(db: Session, user_id: int):
    return update_user(db, user_id, schemas.UserUpdate(is_active=True))

def disable_user(db: Session, user_id: int):
    return update_user(db, user_id, schemas.UserUpdate(is_active=False))

def get_user_panel_names(db: Session, admin_id: int):
    return db.query(models.User.id, models.User.first_name, models.User.last_name).filter(
        models.User.admin_id == admin_id
    ).all()

# User Record CRUD
def create_user_record(db: Session, record: schemas.UserRecordCreate):
    # Calculate fields if it's a debit transaction
    if record.transaction_type == models.TransactionType.DEBIT:
        record.net_weight = record.kg - (record.bags * record.cut_weight)
        record.rough_amount = record.net_weight * record.amount_per_kg
        record.tax = record.rough_amount * 0.01  # 1% tax
        record.levi = record.bags * 5  # 5 per bag
        record.net_amount = round(record.rough_amount + record.tax + record.levi, 2)
    
    db_record = models.UserRecord(
        user_id=record.user_id,
        transaction_type=record.transaction_type,
        bags=record.bags,
        product_type=record.product_type,
        kg=record.kg,
        cut_weight=record.cut_weight,
        net_weight=record.net_weight,
        amount_per_kg=record.amount_per_kg,
        rough_amount=record.rough_amount,
        tax=record.tax,
        levi=record.levi,
        net_amount=record.net_amount,
        credit_amount=record.credit_amount,
        round_off=record.round_off
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record

def get_user_records(db: Session, user_id: int):
    return db.query(models.UserRecord).filter(models.UserRecord.user_id == user_id).all()

def calculate_user_records(db: Session, user_id: int):
    records = get_user_records(db, user_id)
    
    total_debit = 0.0
    total_credit = 0.0
    
    for record in records:
        if record.transaction_type == models.TransactionType.DEBIT:
            total_debit += record.net_amount or 0
        else:  # CREDIT
            total_credit += record.credit_amount or 0
    
    sum_deficit = total_debit - total_credit
    
    return schemas.UserCalculation(
        total_debit=total_debit,
        total_credit=total_credit,
        sum_deficit=sum_deficit
    )

def get_final_users_pending_amount(db: Session, admin_id: int):
    users = get_users_by_admin(db, admin_id)
    total_pending = 0.0
    
    for user in users:
        calculation = calculate_user_records(db, user.id)
        total_pending += calculation.sum_deficit
    
    return total_pending

# Client CRUD
def get_client_by_uuid(db: Session, uuid: str):
    return db.query(models.Client).filter(models.Client.uuid == uuid).first()

def get_clients_by_admin(db: Session, admin_id: int):
    return db.query(models.Client).filter(models.Client.admin_id == admin_id).all()

def get_client_by_id(db: Session, client_id: int):
    return db.query(models.Client).filter(models.Client.id == client_id).first()

def create_client(db: Session, client: schemas.ClientCreate):
    uuid = generate_uuid()
    db_client = models.Client(
        admin_id=client.admin_id,
        uuid=uuid,
        name=client.name,
        username=client.username,
        location=client.location,
        phone_number=client.phone_number
    )
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client

def update_client(db: Session, client_id: int, client_update: schemas.ClientUpdate):
    db_client = get_client_by_id(db, client_id)
    if db_client:
        update_data = client_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_client, key, value)
        db.commit()
        db.refresh(db_client)
    return db_client

# Client Record CRUD
def create_client_record(db: Session, record: schemas.ClientRecordCreate):
    db_record = models.ClientRecord(
        client_id=record.client_id,
        transaction_type=record.transaction_type,
        credit_amount=record.credit_amount,
        debit_amount=record.debit_amount,
        profit_loss=record.profit_loss
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    
    # Update client totals
    update_client_totals(db, record.client_id)
    
    return db_record

def get_client_records(db: Session, client_id: int):
    return db.query(models.ClientRecord).filter(models.ClientRecord.client_id == client_id).all()

def calculate_client_records(db: Session, client_id: int):
    records = get_client_records(db, client_id)
    
    total_debit = 0.0
    total_credit = 0.0
    profit_loss = 0.0
    
    for record in records:
        if record.transaction_type == models.TransactionType.DEBIT:
            total_debit += record.debit_amount or 0
        else:  # CREDIT
            total_credit += record.credit_amount or 0
        
        profit_loss += record.profit_loss or 0
    
    pending = (total_debit - total_credit) + profit_loss
    
    return schemas.ClientCalculation(
        total_debit=total_debit,
        total_credit=total_credit,
        profit_loss=profit_loss,
        pending=pending
    )

def update_client_totals(db: Session, client_id: int):
    calculation = calculate_client_records(db, client_id)
    
    db_client = get_client_by_id(db, client_id)
    if db_client:
        db_client.debit_total = calculation.total_debit
        db_client.credit_total = calculation.total_credit
        db_client.profit_loss_total = calculation.profit_loss
        db.commit()
        db.refresh(db_client)

def get_final_clients_pending_amount(db: Session, admin_id: int):
    clients = get_clients_by_admin(db, admin_id)
    total_pending = 0.0
    
    for client in clients:
        calculation = calculate_client_records(db, client.id)
        total_pending += calculation.pending
    
    return total_pending

# Dashboard
def get_dashboard_data(db: Session, admin_id: int):
    admin = db.query(models.Admin).filter(models.Admin.id == admin_id).first()
    users_count = db.query(models.User).filter(models.User.admin_id == admin_id).count()
    clients_count = db.query(models.Client).filter(models.Client.admin_id == admin_id).count()
    total_users_pending = get_final_users_pending_amount(db, admin_id)
    total_clients_pending = get_final_clients_pending_amount(db, admin_id)
    
    return schemas.Dashboard(
        admin=admin,
        users_count=users_count,
        clients_count=clients_count,
        total_users_pending=total_users_pending,
        total_clients_pending=total_clients_pending
    )
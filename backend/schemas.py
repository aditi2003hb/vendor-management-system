from pydantic import BaseModel, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum

class TransactionType(str, Enum):
    CREDIT = "credit"
    DEBIT = "debit"

# Admin schemas
class AdminBase(BaseModel):
    name: str

class AdminCreate(AdminBase):
    pass

class Admin(AdminBase):
    id: int
    uuid: str
    created_date: datetime
    
    class Config:
        orm_mode = True

# User schemas
class UserBase(BaseModel):
    first_name: str
    last_name: str
    mobile: str
    location: str

class UserCreate(UserBase):
    admin_id: int

class UserUpdate(UserBase):
    is_active: Optional[bool] = True

class User(UserBase):
    id: int
    admin_id: int
    uuid: str
    created_date: datetime
    updated_date: datetime
    is_active: bool
    
    class Config:
        orm_mode = True

# User Record schemas
class UserRecordBase(BaseModel):
    transaction_type: TransactionType
    
    # For debit transactions
    bags: Optional[int] = None
    product_type: Optional[str] = None
    kg: Optional[float] = None
    cut_weight: Optional[float] = None
    net_weight: Optional[float] = None
    amount_per_kg: Optional[float] = None
    rough_amount: Optional[float] = None
    tax: Optional[float] = None
    levi: Optional[float] = None
    net_amount: Optional[float] = None
    
    # For credit transactions
    credit_amount: Optional[float] = None
    round_off: Optional[float] = None

class UserRecordCreate(UserRecordBase):
    user_id: int

class UserRecord(UserRecordBase):
    id: int
    user_id: int
    created_date: datetime
    
    class Config:
        orm_mode = True

# Client schemas
class ClientBase(BaseModel):
    name: str
    username: str
    location: str
    phone_number: str

class ClientCreate(ClientBase):
    admin_id: int

class ClientUpdate(ClientBase):
    pass

class Client(ClientBase):
    id: int
    admin_id: int
    uuid: str
    created_date: datetime
    updated_date: datetime
    debit_total: float
    credit_total: float
    profit_loss_total: float
    
    class Config:
        orm_mode = True

# Client Record schemas
class ClientRecordBase(BaseModel):
    transaction_type: TransactionType
    credit_amount: Optional[float] = None
    debit_amount: Optional[float] = None
    profit_loss: Optional[float] = None

class ClientRecordCreate(ClientRecordBase):
    client_id: int

class ClientRecord(ClientRecordBase):
    id: int
    client_id: int
    created_date: datetime
    
    class Config:
        orm_mode = True

# Dashboard schemas
class Dashboard(BaseModel):
    admin: Admin
    users_count: int
    clients_count: int
    total_users_pending: float
    total_clients_pending: float

# Calculation schemas
class UserCalculation(BaseModel):
    total_debit: float
    total_credit: float
    sum_deficit: float

class ClientCalculation(BaseModel):
    total_debit: float
    total_credit: float
    profit_loss: float
    pending: float
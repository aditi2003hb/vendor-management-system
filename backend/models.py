from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, ForeignKey, Enum
from sqlalchemy.orm import relationship
from .database import Base
import datetime
import enum

class TransactionType(enum.Enum):
    CREDIT = "credit"
    DEBIT = "debit"

class Admin(Base):
    __tablename__ = "admins"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    uuid = Column(String, unique=True, index=True)
    created_date = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Relationships
    users = relationship("User", back_populates="admin")
    clients = relationship("Client", back_populates="admin")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admins.id"))
    uuid = Column(String, unique=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    mobile = Column(String)
    location = Column(String)
    created_date = Column(DateTime, default=datetime.datetime.utcnow)
    updated_date = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    admin = relationship("Admin", back_populates="users")
    records = relationship("UserRecord", back_populates="user")

class UserRecord(Base):
    __tablename__ = "user_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    transaction_type = Column(Enum(TransactionType))
    created_date = Column(DateTime, default=datetime.datetime.utcnow)
    
    # For debit transactions
    bags = Column(Integer, nullable=True)
    product_type = Column(String, nullable=True)
    kg = Column(Float, nullable=True)
    cut_weight = Column(Float, nullable=True)
    net_weight = Column(Float, nullable=True)
    amount_per_kg = Column(Float, nullable=True)
    rough_amount = Column(Float, nullable=True)
    tax = Column(Float, nullable=True)
    levi = Column(Float, nullable=True)
    net_amount = Column(Float, nullable=True)
    
    # For credit transactions
    credit_amount = Column(Float, nullable=True)
    round_off = Column(Float, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="records")

class Client(Base):
    __tablename__ = "clients"
    
    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admins.id"))
    uuid = Column(String, unique=True, index=True)
    name = Column(String)
    username = Column(String)
    location = Column(String)
    phone_number = Column(String)
    created_date = Column(DateTime, default=datetime.datetime.utcnow)
    updated_date = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
    debit_total = Column(Float, default=0.0)
    credit_total = Column(Float, default=0.0)
    profit_loss_total = Column(Float, default=0.0)
    
    # Relationships
    admin = relationship("Admin", back_populates="clients")
    records = relationship("ClientRecord", back_populates="client")

class ClientRecord(Base):
    __tablename__ = "client_records"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clients.id"))
    transaction_type = Column(Enum(TransactionType))
    created_date = Column(DateTime, default=datetime.datetime.utcnow)
    credit_amount = Column(Float, nullable=True)
    debit_amount = Column(Float, nullable=True)
    profit_loss = Column(Float, nullable=True)
    
    # Relationships
    client = relationship("Client", back_populates="records")
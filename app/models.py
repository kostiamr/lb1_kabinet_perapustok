from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String)  # 'admin' / 'user'

class Employee(Base):
    __tablename__ = "employees"
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True, nullable=False)
    position = Column(String, nullable=True)
    passes = relationship("Pass", back_populates="employee", cascade="all, delete")

class Pass(Base):
    __tablename__ = "passes"
    id = Column(Integer, primary_key=True, index=True)
    number = Column(String, unique=True, index=True, nullable=False)
    type = Column(String, default="temporary")   # temporary / permanent
    status = Column(String, default="active")    # active / blocked / expired
    issued_at = Column(DateTime, default=datetime.utcnow)
    employee_id = Column(Integer, ForeignKey("employees.id"))
    employee = relationship("Employee", back_populates="passes")
    logs = relationship("AccessLog", back_populates="pass_ref", cascade="all, delete")

class AccessLog(Base):
    __tablename__ = "access_logs"
    id = Column(Integer, primary_key=True, index=True)
    pass_id = Column(Integer, ForeignKey("passes.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)
    action = Column(String)   # enter / exit
    note = Column(String, nullable=True)
    pass_ref = relationship("Pass", back_populates="logs")

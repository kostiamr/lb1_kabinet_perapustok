from sqlalchemy.orm import Session
from . import models

# Users
def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, username: str, hashed_password: str, role: str = "user"):
    u = models.User(username=username, hashed_password=hashed_password, role=role)
    db.add(u); db.commit(); db.refresh(u)
    return u

# Employees
def list_employees(db: Session):
    return db.query(models.Employee).all()

def create_employee(db: Session, full_name: str, position: str | None = None):
    e = models.Employee(full_name=full_name, position=position)
    db.add(e); db.commit(); db.refresh(e)
    return e

# Passes
def list_passes(db: Session):
    return db.query(models.Pass).all()

def get_pass(db: Session, pass_id: int):
    return db.query(models.Pass).filter(models.Pass.id == pass_id).first()

def create_pass(db: Session, number: str, type: str, status: str, employee_id: int):
    p = models.Pass(number=number, type=type, status=status, employee_id=employee_id)
    db.add(p); db.commit(); db.refresh(p)
    return p

def update_pass(db: Session, pass_id: int, number: str, type: str, status: str, employee_id: int):
    p = get_pass(db, pass_id)
    if not p: return None
    p.number, p.type, p.status, p.employee_id = number, type, status, employee_id
    db.commit(); db.refresh(p)
    return p

def delete_pass(db: Session, pass_id: int):
    p = get_pass(db, pass_id)
    if not p: return None
    db.delete(p); db.commit()
    return p

# Logs
def list_logs(db: Session):
    return db.query(models.AccessLog).order_by(models.AccessLog.timestamp.desc()).all()

def create_log(db: Session, pass_id: int, action: str, note: str | None = None):
    l = models.AccessLog(pass_id=pass_id, action=action, note=note)
    db.add(l); db.commit(); db.refresh(l)
    return l

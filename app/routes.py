from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from . import crud, database

router = APIRouter()  # без prefix
templates = Jinja2Templates(directory="app/templates")


def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def current_user(request: Request):
    return {"username": request.cookies.get("username","guest"),
            "role": request.cookies.get("role","user")}

def require_admin(user): return user.get("role") == "admin"

@router.get("/", response_class=HTMLResponse, tags=["UI"])
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "user": current_user(request)})

# Перепустки
@router.get("/passes", response_class=HTMLResponse, tags=["UI"])
def passes_page(request: Request, db: Session = Depends(get_db)):
    passes = crud.list_passes(db)
    employees = crud.list_employees(db)
    return templates.TemplateResponse("passes.html",
                                      {"request": request, "passes": passes, "employees": employees, "user": current_user(request)})

@router.post("/passes/create", tags=["UI"])
def passes_create(request: Request, number: str = Form(...), type: str = Form(...),
                  status: str = Form(...), employee_id: int = Form(...), db: Session = Depends(get_db)):
    if not require_admin(current_user(request)): return RedirectResponse("/passes", status_code=303)
    crud.create_pass(db, number, type, status, employee_id)
    return RedirectResponse("/passes", status_code=303)


@router.get("/admin/seed", tags=["UI"])
def admin_seed(request: Request, db: Session = Depends(get_db)):
    user = current_user(request)
    if user.get("role") != "admin":
        return RedirectResponse("/login", status_code=303)
    e = crud.create_employee(db, "Демо Співробітник", "Інженер")
    crud.create_pass(db, "D-0001", "temporary", "active", e.id)
    return RedirectResponse("/passes", status_code=303)

@router.get("/passes/edit/{pass_id}", response_class=HTMLResponse, tags=["UI"])
def passes_edit(request: Request, pass_id: int, db: Session = Depends(get_db)):
    if not require_admin(current_user(request)): return RedirectResponse("/passes", status_code=303)
    p = crud.get_pass(db, pass_id); employees = crud.list_employees(db)
    if not p: return RedirectResponse("/passes", status_code=303)
    return templates.TemplateResponse("edit_pass.html",
                                      {"request": request, "p": p, "employees": employees, "user": current_user(request)})

@router.post("/passes/update/{pass_id}", tags=["UI"])
def passes_update(request: Request, pass_id: int, number: str = Form(...), type: str = Form(...),
                  status: str = Form(...), employee_id: int = Form(...), db: Session = Depends(get_db)):
    if not require_admin(current_user(request)): return RedirectResponse("/passes", status_code=303)
    crud.update_pass(db, pass_id, number, type, status, employee_id)
    return RedirectResponse("/passes", status_code=303)

@router.get("/passes/delete/{pass_id}", tags=["UI"])
def passes_delete(request: Request, pass_id: int, db: Session = Depends(get_db)):
    if not require_admin(current_user(request)): return RedirectResponse("/passes", status_code=303)
    crud.delete_pass(db, pass_id)
    return RedirectResponse("/passes", status_code=303)

# Співробітники
@router.get("/employees", response_class=HTMLResponse, tags=["UI"])
def employees_page(request: Request, db: Session = Depends(get_db)):
    employees = crud.list_employees(db)
    return templates.TemplateResponse("employees.html",
                                      {"request": request, "employees": employees, "user": current_user(request)})

@router.post("/employees/create", tags=["UI"])
def employees_create(request: Request, full_name: str = Form(...), position: str = Form(""),
                     db: Session = Depends(get_db)):
    if not require_admin(current_user(request)): return RedirectResponse("/employees", status_code=303)
    crud.create_employee(db, full_name, position or None)
    return RedirectResponse("/employees", status_code=303)

# Журнал
@router.get("/logs", response_class=HTMLResponse, tags=["UI"])
def logs_page(request: Request, db: Session = Depends(get_db)):
    logs = crud.list_logs(db); passes = crud.list_passes(db)
    return templates.TemplateResponse("logs.html",
                                      {"request": request, "logs": logs, "passes": passes, "user": current_user(request)})

@router.post("/logs/create", tags=["UI"])
def logs_create(request: Request, pass_id: int = Form(...), action: str = Form(...), note: str = Form(""),
                db: Session = Depends(get_db)):
    if not require_admin(current_user(request)): return RedirectResponse("/logs", status_code=303)
    crud.create_log(db, pass_id, action, note or None)
    return RedirectResponse("/logs", status_code=303)

# JSON API (для REST перевірки)
@router.get("/api/passes", tags=["API"])
def api_passes(db: Session = Depends(get_db)):
    return [{"id": p.id, "number": p.number, "type": p.type,
             "status": p.status, "employee": p.employee.full_name if p.employee else None}
            for p in crud.list_passes(db)]

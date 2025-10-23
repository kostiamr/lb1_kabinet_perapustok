from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from .database import SessionLocal
from . import crud

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/login", response_class=HTMLResponse, tags=["UI"])
def login_form(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "user": _user(request)})

@router.post("/login", tags=["UI"])
def login(username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()
    user = crud.get_user_by_username(db, username)
    if not user:
        role = "admin" if username.lower() == "admin" else "user"
        user = crud.create_user(db, username=username, hashed_password=password, role=role)
    resp = RedirectResponse("/", status_code=303)
    resp.set_cookie("username", user.username)
    resp.set_cookie("role", user.role)
    return resp

@router.get("/logout", tags=["UI"])
def logout():
    resp = RedirectResponse("/", status_code=303)
    resp.delete_cookie("username")
    resp.delete_cookie("role")
    return resp

def _user(request: Request):
    return {
        "username": request.cookies.get("username", "guest"),
        "role": request.cookies.get("role", "user"),
    }

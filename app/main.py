from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from . import models, database
from .routes import router as app_router
from .auth import router as auth_router

app = FastAPI(
    title="Кабінет перепусток (Лабораторна №1)",
    description=("REST + HTML на FastAPI з SQLAlchemy ORM.\n"
                 "Сутності: Employee, Pass, AccessLog. CRUD для Pass.\n"
                 "Ролі: admin/user. Автор: Марцинюк Костянтин (Martsyniuk Kostiantyn)."),
    version="1.0.0",
    contact={"name": "Martsyniuk Kostiantyn", "email": "student@example.com"},
    license_info={"name": "MIT"},
    openapi_tags=[{"name": "UI", "description": "HTML-сторінки (Jinja2)"},
                  {"name": "API", "description": "JSON REST ендпоїнти"}],
)

models.Base.metadata.create_all(bind=database.engine)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# редирект з кореня — щоб точно було не 404
@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/passes")

app.include_router(auth_router)
app.include_router(app_router)

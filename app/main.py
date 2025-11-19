from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from sqlmodel import SQLModel, Session, create_engine, select
from .models import Note

app = FastAPI()

templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

engine = create_engine("sqlite:///notes.db")

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)

@app.get("/")
def home(request: Request):
    with Session(engine) as session:
        notes = session.exec(select(Note)).all()
    return templates.TemplateResponse("index.html", {"request": request, "notes": notes})

@app.get("/add")
def add_note_page(request: Request):
    return templates.TemplateResponse("add_note.html", {"request": request})

@app.post("/add")
async def add_note(request: Request):
    form = await request.form()
    title = form.get("title")
    content = form.get("content")
    with Session(engine) as session:
        note = Note(title=title, content=content)
        session.add(note)
        session.commit()
    return RedirectResponse("/", status_code=302)

@app.post("/debug")
async def debug(request: Request):
    form = await request.form()
    print(form)
    return {"form": dict(form)}

@app.post("/delete/{note_id}")
def delete_note(note_id: int):
    with Session(engine) as session:
        note = session.get(Note, note_id)
        if note:
            session.delete(note)
            session.commit()
    return RedirectResponse("/", status_code=302)

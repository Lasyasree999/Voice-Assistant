from dotenv import load_dotenv
load_dotenv("backend/.env")

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from backend.connection import init_db
from backend.auth import auth1

from backend.routes import (
    tasks,
    reminders,
    documents,
    workflows,
    voice,
    analytics,
    users
)

from backend.routes.documents import email_router


app = FastAPI(
    title="Voice-to-Execution Assistant",
    version="1.0.0"
)


app.mount("/static", StaticFiles(directory="static"), name="static")

Path("backend/generated_docs").mkdir(parents=True, exist_ok=True)

app.mount(
    "/generated_docs",
    StaticFiles(directory="backend/generated_docs"),
    name="generated_docs"
)

templates = Jinja2Templates(directory="frontend")


@app.on_event("startup")
async def startup():
    await init_db()


app.include_router(auth1.router)
app.include_router(tasks.router)
app.include_router(reminders.router)
app.include_router(documents.router)
app.include_router(email_router)
app.include_router(workflows.router)
app.include_router(voice.router)
app.include_router(analytics.router)
app.include_router(users.router)


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/voice", response_class=HTMLResponse)
async def voice_page(request: Request):
    return templates.TemplateResponse("voice_assistant.html", {"request": request})


@app.get("/tasks", response_class=HTMLResponse)
async def tasks_page(request: Request):
    return templates.TemplateResponse("tasks.html", {"request": request})


@app.get("/reminders", response_class=HTMLResponse)
async def reminders_page(request: Request):
    return templates.TemplateResponse("reminders.html", {"request": request})


@app.get("/documents", response_class=HTMLResponse)
async def documents_page(request: Request):
    return templates.TemplateResponse("documents.html", {"request": request})


@app.get("/emails", response_class=HTMLResponse)
async def emails_page(request: Request):
    return templates.TemplateResponse("emails.html", {"request": request})


@app.get("/notes", response_class=HTMLResponse)
async def notes_page(request: Request):
    return templates.TemplateResponse("notes.html", {"request": request})


@app.get("/summaries", response_class=HTMLResponse)
async def summaries_page(request: Request):
    return templates.TemplateResponse("summaries.html", {"request": request})


@app.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request):
    return templates.TemplateResponse("reports.html", {"request": request})


@app.get("/workflows", response_class=HTMLResponse)
async def workflows_page(request: Request):
    return templates.TemplateResponse("workflows.html", {"request": request})


@app.get("/analytics", response_class=HTMLResponse)
async def analytics_page(request: Request):
    return templates.TemplateResponse("analytics.html", {"request": request})


@app.get("/history", response_class=HTMLResponse)
async def history_page(request: Request):
    return templates.TemplateResponse("history.html", {"request": request})


@app.get("/profile", response_class=HTMLResponse)
async def profile_page(request: Request):
    return templates.TemplateResponse("profile.html", {"request": request})


@app.get("/logout")
async def logout():
    return RedirectResponse("/login")


@app.get("/health")
async def health():
    return {"status": "running"}
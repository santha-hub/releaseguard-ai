from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src.release_checker import inspect_url_with_chromium, summarize_release

load_dotenv()

app = FastAPI(title="ReleaseGuard AI")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        request,
        "index.html",
        {"result": None, "notes": "", "url": ""},
    )


@app.post("/analyze", response_class=HTMLResponse)
def analyze(
    request: Request,
    notes: str = Form(...),
    url: str = Form(""),
):
    cleaned_url = url.strip()
    url_check = inspect_url_with_chromium(cleaned_url) if cleaned_url else None
    summary = summarize_release(notes, url_check=url_check)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "result": summary,
            "url_check": url_check,
            "notes": notes,
            "url": cleaned_url,
        },
    )
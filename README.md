@"
# ReleaseGuard AI

ReleaseGuard AI is a local demo web application and release-readiness helper designed to inspect release notes, check target URLs with Chromium, and generate structured release summaries.

## Quick Start (Windows PowerShell)

1. **Clone & enter the repo**
   git clone <your-repo-url> releaseguard-ai
   cd releaseguard-ai
2. **Create & activate virtual environment**
    
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
3. **Install dependencies & Chromium**
    
    pip install -r requirements.txt
    playwright install chromium
4. **Configure environment variables**
    
    Copy-Item .env.example .env
    notepad .env
    Run the local demo web app


uvicorn app.main:app --reload
Open http://127.0.0.1:8000 in your browser.
"@ | Out-File -FilePath README.md -Encoding utf8


---

### 7. Build and Run the Local Demo Web Application

Write `src\release_checker.py`:

```powershell
@"
import os
from google import genai
from playwright.sync_api import sync_playwright


def inspect_url_with_chromium(url: str) -> dict:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            response = page.goto(url, wait_until="domcontentloaded", timeout=10000)
            status = response.status if response else None
            title = page.title()
            return {"url": url, "status": status, "title": title, "reachable": True}
        except Exception as exc:
            return {"url": url, "status": None, "title": None, "reachable": False, "error": str(exc)}
        finally:
            browser.close()


def summarize_release(notes: str, url_check: dict | None = None) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        lines = [line.strip("- ").strip() for line in notes.splitlines() if line.strip()]
        summary = f"Local draft check ({len(lines)} items): " + ("; ".join(lines[:3]) or "No notes provided.")
        if url_check:
            summary += f" | Target {url_check.get('url')} reachable={url_check.get('reachable')} (status={url_check.get('status')})."
        return summary

    client = genai.Client(api_key=api_key)
    context_block = f"\nBrowser check result: {url_check}" if url_check else ""
    prompt = (
        "You are ReleaseGuard AI. Summarize these release notes into Risks, Highlights, "
        f"and Go/No-Go readiness in concise bullet points.{context_block}\n\nRelease Notes:\n{notes}"
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.text or "No summary returned."
"@ | Out-File -FilePath src\release_checker.py -Encoding utf8
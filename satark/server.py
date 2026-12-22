"""Web app and JSON API.

Run: python -m satark.server  (then open http://127.0.0.1:8000)
"""

from __future__ import annotations

import os
from pathlib import Path

from urllib.parse import parse_qs, quote

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import llm, ocr
from .engine import Checker

STATIC = Path(__file__).resolve().parent / "static"
MAX_LEN = 5000

app = FastAPI(title="Satark", description="Checks a message for Indian scam tricks and shows its evidence.",
              docs_url="/api/docs", redoc_url=None)
checker = Checker(use_llm=os.environ.get("SATARK_LOCAL_AI", "auto") != "off")
MAX_BODY = 32_000
MAX_IMAGE = 8_000_000

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
                               "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


@app.middleware("http")
async def guard(request: Request, call_next):
    length = request.headers.get("content-length")
    limit = MAX_IMAGE if request.url.path in ("/api/check-image", "/share") else MAX_BODY
    if length and length.isdigit() and int(length) > limit:
        return JSONResponse({"detail": "That request is too large. Paste just the message."}, status_code=413)
    response = await call_next(request)
    for k, v in SECURITY_HEADERS.items():
        if k == "Content-Security-Policy" and request.url.path.startswith("/api/docs"):
            continue  # the API docs page loads its viewer from a CDN
        response.headers.setdefault(k, v)
    return response


class CheckRequest(BaseModel):
    message: str = Field(..., description="The message text, as received")
    sender: str | None = Field(None, description="Sender name or number, if known (e.g. AX-HDFCBK-T)")
    use_ai: bool = Field(False, description="Also ask the local AI, if it is running. Off by default: it raises false alarms")


@app.post("/api/check")
def api_check(req: CheckRequest) -> JSONResponse:
    text = req.message.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Paste a message to check.")
    if len(text) > MAX_LEN:
        raise HTTPException(status_code=422, detail=f"That message is longer than {MAX_LEN} characters. Paste just the message.")
    use_ai = req.use_ai and checker.use_llm
    verdict = checker.check(text, sender=req.sender, use_llm=use_ai)
    data = verdict.to_dict()
    data["message"] = text
    return JSONResponse(data)


class RedTeamRequest(BaseModel):
    message: str = Field(..., max_length=MAX_LEN)


@app.post("/api/redteam")
def api_redteam(req: RedTeamRequest) -> JSONResponse:
    """Plays the scammer: rewrites the message a few words at a time to get past Satark."""
    from .redteam import ALL_FAMILIES, attack
    text = req.message.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Paste a message to check.")
    # A fixed search (same seed, same candidate budget) so the result is the same on any machine;
    # the time limit is only a safety net for very long messages.
    a = attack(text, checker, max_edits=4, beam=2, families=ALL_FAMILIES, limit=24, time_limit=30.0)
    return JSONResponse({"fooled": a.fooled, "tried": a.tried,
                         "steps": [{"text": s.text, "score": s.score, "level": s.level, "edit": s.edit} for s in a.steps]})


@app.post("/api/check-image")
async def api_check_image(image: UploadFile = File(...), sender: str | None = None,
                          use_ai: bool = False) -> JSONResponse:
    if not ocr.available():
        raise HTTPException(status_code=501, detail="Screenshot reading isn't installed. Paste the message text instead.")
    data = await image.read(MAX_IMAGE + 1)
    if len(data) > MAX_IMAGE:
        raise HTTPException(status_code=413, detail="That image is too large. Try a smaller screenshot.")
    try:
        text = ocr.read_text(data)
    except Exception:
        raise HTTPException(status_code=422, detail="Satark couldn't read that image. Try a clearer screenshot, or paste the text.")
    if not text.strip():
        raise HTTPException(status_code=422, detail="No text found in that image. Hindi screenshots can't be read yet; paste the text instead.")
    verdict = checker.check(text[:5000], sender=sender, use_llm=use_ai and checker.use_llm)
    out = verdict.to_dict()
    out["message"] = text[:5000]
    out["from_image"] = True
    return JSONResponse(out)


@app.get("/api/status")
def api_status() -> dict:
    return {
        "text_model": checker.model.ready,
        "local_ai": checker.use_llm and llm.available(),
        "local_ai_model": llm.MODEL,
        "screenshots": ocr.available(),
    }


@app.get("/manifest.webmanifest")
def manifest() -> FileResponse:
    return FileResponse(STATIC / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js")
def service_worker() -> FileResponse:
    # Served from the root so it can control the whole app.
    return FileResponse(STATIC / "sw.js", media_type="text/javascript")


@app.post("/share")
async def share_target(request: Request) -> RedirectResponse:
    """Android share sheet (Web Share Target). The service worker normally handles this in the
    browser; this route covers the first share before it is installed. Text goes into the URL
    fragment, which browsers never send to a server, so it stays out of access logs. A shared
    screenshot is read here and only its text is passed on."""
    form = await request.form()
    parts = [str(form.get(k) or "") for k in ("title", "text", "url")]
    shared = "\n".join(p for p in parts if p)
    image = form.get("image")
    if not shared and image is not None and hasattr(image, "read") and ocr.available():
        try:
            shared = ocr.read_text(await image.read(MAX_IMAGE))
        except Exception:
            shared = ""
    return RedirectResponse("/#share=" + quote(shared[:5000]), status_code=303)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html", media_type="text/html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")


def main() -> None:
    import uvicorn

    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    main()

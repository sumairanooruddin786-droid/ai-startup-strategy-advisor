"""FastAPI app (Vercel finds `app` here). API docs: /docs"""
import logging
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ValidationError

from .agents import AGENTS
from .graph import next_agent, workflow
from .pdf import build_pdf

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("advisor")

app = FastAPI(title="AI Startup Strategy Advisor", version="1.0")
WEB = Path(__file__).resolve().parent.parent / "frontend"


class Session(BaseModel):
    """Session memory is kept by the browser and sent with every request."""
    idea: str = Field(min_length=20, max_length=1500)
    results: dict[str, dict] = {}
    approved: bool = False
    notes: str = Field(default="", max_length=800)


def checked(results: dict) -> dict:
    if len(str(results)) > 60_000:
        raise HTTPException(413, "Session is too large.")
    try:
        for name, data in results.items():
            AGENTS[name][0].model_validate(data)
    except (KeyError, ValidationError):
        raise HTTPException(422, "Saved session is invalid. Start a new one.")
    return results


@app.get("/api/health")
def health():
    return {"status": "ok", "groq_key_configured": bool(os.getenv("GROQ_API_KEY"))}


@app.post("/api/step")
def step(session: Session):
    """Run the next agent. The pitch agent needs approved=true."""
    if not os.getenv("GROQ_API_KEY"):
        raise HTTPException(500, "GROQ_API_KEY is not configured.")
    state = {"idea": session.idea, "approved": session.approved,
             "notes": session.notes, **checked(session.results)}
    agent = next_agent(state)
    try:
        output = workflow.invoke(state)
    except Exception:
        log.exception("agent=%s failed", agent)
        raise HTTPException(502, "The agent failed, possibly a Groq rate limit. "
                                 "Wait a minute and press Retry.")
    results = {name: output[name] for name in AGENTS if output.get(name)}
    upcoming = next_agent(results)
    return {"results": results, "next": upcoming,
            "awaiting_approval": upcoming == "pitch" and not session.approved}


@app.post("/api/pdf")
def pdf(session: Session):
    results = checked(session.results)
    full_keys = {"finance": "forecast"}
    if any(n not in results for n in AGENTS) or full_keys["finance"] not in results["finance"]:
        raise HTTPException(400, "Finish all agents before exporting.")
    return Response(build_pdf(session.idea, results), media_type="application/pdf",
                    headers={"Content-Disposition": 'attachment; filename="strategy.pdf"'})


@app.get("/")
def home():
    return FileResponse(WEB / "index.html")


@app.get("/style.css")
def style():
    return FileResponse(WEB / "style.css")


@app.get("/app.js")
def script():
    return FileResponse(WEB / "app.js")

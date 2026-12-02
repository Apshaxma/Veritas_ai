import asyncio
import json
import logging
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from langsmith import tracing_context
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import Request as HTTPRequest

from veritas import store
from veritas.engine import initial, run
from veritas.export import export
from veritas.models import suggestions
from veritas.schema import Plan, Request, Schema, plan
from veritas.search import ROOT, configured

jobs: dict[str, asyncio.Task] = {}


@asynccontextmanager
async def lifespan(app):
    with store.db() as db:
        db.execute("UPDATE sessions SET status='interrupted' WHERE status='running'")
    yield
    for job in list(jobs.values()):
        job.cancel()
    await asyncio.gather(*jobs.values(), return_exceptions=True)


app = FastAPI(title="Veritas AI", lifespan=lifespan)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["127.0.0.1", "localhost", "testserver", "[::1]"],
)
app.mount("/assets", StaticFiles(directory=ROOT / "assets"), name="assets")


@app.middleware("http")
async def local_origin(request: HTTPRequest, call_next):
    origin = request.headers.get("origin")
    if (
        request.method not in {"GET", "HEAD", "OPTIONS"}
        and origin
        and origin != str(request.base_url).rstrip("/")
    ):
        return Response("Cross-origin write denied", status_code=403)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


class Session(Schema):
    id: str
    status: str
    state: dict


@app.get("/")
def home():
    return FileResponse(ROOT / "assets/index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/evaluation")
def evaluation():
    return json.loads((ROOT / "fixtures/results.json").read_text())["summary"]


@app.get("/sessions")
def sessions():
    with store.db() as db:
        return [
            dict(id=i, status=status, question=json.loads(raw)["plan"]["objective"])
            for i, status, raw in db.execute(
                "SELECT * FROM sessions ORDER BY rowid DESC LIMIT 100"
            )
        ]


@app.get("/sessions/{ident}", response_model=Session)
def get(ident: str):
    try:
        return store.read(ident)
    except KeyError:
        raise HTTPException(404, "Unknown session") from None


@app.post("/sessions", response_model=Session, status_code=201)
async def create(r: Request):
    try:
        configured(r)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None
    p = plan(r)
    tokens = None
    if r.model != "offline":
        try:
            async with asyncio.timeout(12):
                p.queries, tokens = await suggestions(r.model, p.objective)
        except Exception:
            raise HTTPException(502, "Planning provider failed") from None
    return get(store.create(initial(p, int(r.model != "offline"), tokens)))


@app.put("/sessions/{ident}/plan", response_model=Session)
async def approve(ident: str, p: Plan):
    rec = get(ident)
    if rec["status"] not in ("draft", "approved"):
        raise HTTPException(409, "Plan already executed")
    if p.budget != Request.model_validate(rec["state"]["plan"]["budget"]):
        raise HTTPException(422, "Create a new session to change the execution budget")
    store.save(
        ident,
        "approved",
        initial(p, rec["state"]["model_calls"], rec["state"]["tokens"]),
    )
    return get(ident)


async def execute(ident, s):
    def checkpoint(state):
        store.save(ident, "running", state)

    try:
        with tracing_context(enabled=False):
            result = await run(s, checkpoint=checkpoint)
        status = "partial" if result["missing"] or result["errors"] else "complete"
    except (Exception, asyncio.CancelledError) as exc:
        result = get(ident)["state"]
        status = (
            "cancelled"
            if isinstance(exc, asyncio.CancelledError)
            else "timed_out"
            if isinstance(exc, TimeoutError)
            else "failed"
        )
        result["errors"].append(type(exc).__name__)
    finally:
        jobs.pop(ident, None)
    store.save(ident, status, result)
    logging.getLogger("veritas").info(
        json.dumps(dict(session=ident, status=status, searches=len(result["searched"])))
    )


@app.post("/sessions/{ident}/execute", response_model=Session)
async def start(ident: str):
    rec = get(ident)
    if rec["status"] not in ("approved", "cancelled", "interrupted", "failed") or jobs:
        raise HTTPException(409, "Approve a plan and allow the active run to finish")
    store.save(ident, "running", rec["state"])
    jobs[ident] = asyncio.create_task(execute(ident, rec["state"]))
    return get(ident)


@app.post("/sessions/{ident}/cancel")
async def cancel(ident: str):
    get(ident)
    if ident in jobs:
        task = jobs[ident]
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        if jobs.get(ident) is task:
            jobs.pop(ident)
            store.save(ident, "cancelled", get(ident)["state"])
    return get(ident)


@app.delete("/sessions/{ident}")
async def delete(ident: str):
    get(ident)
    if ident in jobs:
        raise HTTPException(409, "Cancel the active session first")
    with store.db() as db:
        db.execute("DELETE FROM sessions WHERE id=?", (ident,))
    return {"deleted": True}


@app.get("/sessions/{ident}/export/{fmt}")
def download(ident: str, fmt: Literal["html", "md", "json"]):
    s = get(ident)
    if s["status"] not in ("partial", "complete"):
        raise HTTPException(409, "Report unavailable")
    return Response(
        export(s["state"], fmt),
        media_type={
            "html": "text/html",
            "md": "text/markdown",
            "json": "application/json",
        }[fmt],
        headers={
            "Content-Disposition": f'attachment; filename="veritas.{fmt}"',
            "Content-Security-Policy": "default-src 'none'",
        },
    )


@app.get("/sessions/{ident}/{section}")
def inspect(
    ident: str,
    section: Literal["sources", "evidence", "claims", "report", "plan", "disputes"],
):
    return get(ident)["state"][section]

import secrets
import sqlite3
from contextlib import closing
from pathlib import Path

from alembic.script import ScriptDirectory
from fastapi import FastAPI, Response, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from . import auth
from .storage import ROOT, config, engine_for


def create_app(database: Path, demo=False, background=False) -> FastAPI:
    from contextlib import asynccontextmanager
    from threading import Event, Thread

    from .telemetry import worker

    @asynccontextmanager
    async def lifespan(app):
        stop = Event()
        thread = Thread(target=worker, args=(app.state.engine, stop, demo), daemon=True)
        if background:
            thread.start()
            if demo:
                from .telegram import run

                sender = Thread(target=run, args=(app.state.engine, stop), daemon=True)
                sender.start()
        try:
            yield
        finally:
            stop.set()
            if background:
                thread.join()
                if demo:
                    sender.join(timeout=8)
            app.state.engine.dispose()

    app = FastAPI(
        lifespan=lifespan,
        title="VaxGuard AI",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )
    expected = ScriptDirectory.from_config(config()).get_current_head()
    from starlette.middleware.trustedhost import TrustedHostMiddleware

    app.add_middleware(
        TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1", "testserver"]
    )
    app.state.cookie = "vg_demo" if demo else "vg"
    app.state.demo = demo
    app.state.sockets = 0
    app.state.key = secrets.token_bytes(32)
    app.state.engine = engine_for(database)
    app.state.dummy = auth.hasher.hash(secrets.token_hex())
    app.include_router(auth.router)

    from sqlalchemy.exc import OperationalError

    @app.exception_handler(OperationalError)
    async def unavailable(request, exc):
        return JSONResponse({"detail": "Storage unavailable. Check diagnostics."}, 503)

    @app.exception_handler(IntegrityError)
    async def conflict(request, exc):
        return JSONResponse({"detail": "Conflicting record"}, 409)

    @app.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse(
            {
                "detail": "Invalid fields: "
                + ", ".join(str(e["loc"][-1]) for e in exc.errors() if e["loc"])
            },
            422,
        )

    @app.get("/api/v1/health")
    def health(response: Response) -> dict[str, str]:
        try:
            uri = database.resolve().as_uri() + "?mode=ro"
            with closing(sqlite3.connect(uri, uri=True, timeout=1)) as db:
                if db.execute("SELECT version_num FROM alembic_version").fetchall() == [
                    (expected,)
                ]:
                    db.execute("SELECT id FROM audit_event LIMIT 1")
                    return {"status": "ready"}
        except sqlite3.Error:
            pass
        response.status_code = 503
        return {"status": "unavailable"}

    from . import registry

    app.include_router(registry.router)
    from . import telemetry

    app.include_router(telemetry.router)
    from . import monitor

    app.include_router(monitor.router)
    from . import incidents

    app.include_router(incidents.router)
    from . import inventory

    app.include_router(inventory.router)
    from . import transport

    from . import watch  # register shipment responses

    app.include_router(transport.router)
    from . import reports

    app.include_router(reports.router)
    from . import study

    app.include_router(study.router)
    from . import bookings

    app.include_router(bookings.router)
    from . import tracking

    app.include_router(tracking.router)
    from . import commerce

    app.include_router(commerce.router)
    from . import customers
    from fastapi.responses import FileResponse

    app.include_router(customers.router)

    @app.get("/")
    @app.get("/index.html")
    @app.get("/services")
    def home(request: Request):
        if "lot" in request.query_params:
            from fastapi.responses import RedirectResponse
            from urllib.parse import urlencode

            return RedirectResponse(
                "/employee?" + urlencode({"lot": request.query_params["lot"]})
            )
        return FileResponse(ROOT / "out" / "preview" / "index.html")

    @app.middleware("http")
    async def privacy(request, call_next):
        if request.method in ("POST", "PATCH") and request.url.path.startswith(
            ("/api/v1/public/", "/api/v1/employee/", "/api/v1/customer/")
        ):
            size = request.headers.get("content-length", "0")
            if (
                not size.isdecimal()
                or len(size) > 8
                or int(size) > 16384
                or request.headers.get("transfer-encoding")
            ):
                return JSONResponse({"detail": "Request too large"}, 413)
        result = await call_next(request)
        if request.url.path.startswith("/api/"):
            result.headers["Cache-Control"] = "private, no-store"
        result.headers["Referrer-Policy"] = "no-referrer"
        result.headers["X-Content-Type-Options"] = "nosniff"
        result.headers["X-Frame-Options"] = "DENY"
        return result

    @app.get("/track")
    @app.get("/book")
    @app.get("/quote")
    @app.get("/support")
    def enquiry():
        return FileResponse(ROOT / "out" / "customer.html")

    @app.get("/customer")
    @app.get("/employee")
    def portal(request: Request):
        return FileResponse(ROOT / "out" / (request.url.path[1:] + ".html"))

    if (ROOT / "out" / "index.html").exists():
        from fastapi.staticfiles import StaticFiles

        app.mount("/", StaticFiles(directory=ROOT / "out", html=True))
    return app


app = create_app(ROOT / "data" / "local.sqlite", background=True)

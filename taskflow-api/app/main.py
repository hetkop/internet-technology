"""ASGI entry point and translation of storage errors into HTTP responses."""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import catalog, work
from app.config import settings
from app.database import DatabaseSession
from app.storage import RecordMissing

log = logging.getLogger("taskflow")


def report_missing(_request: Request, exception: Exception) -> JSONResponse:
    assert isinstance(exception, RecordMissing)
    log.warning("Missing %s #%d", exception.resource, exception.key)
    return JSONResponse({"detail": str(exception)}, status_code=404)


def report_conflict(_request: Request, _exception: Exception) -> JSONResponse:
    log.warning("A write was rejected by a database constraint")
    return JSONResponse({"detail": "Data integrity conflict"}, status_code=409)


def report_unavailable(_request: Request, exception: Exception) -> JSONResponse:
    log.error("Database operation unavailable: %s", type(exception).__name__)
    return JSONResponse({"detail": "Database unavailable"}, status_code=503)


def health(session: DatabaseSession) -> JSONResponse:
    try:
        session.execute(select(1))
    except SQLAlchemyError as exception:
        log.critical("Database ping failed: %s", type(exception).__name__)
        return JSONResponse({"status": "error", "database": "down"}, status_code=503)

    log.debug("Database ping succeeded")
    return JSONResponse({"status": "ok", "database": "up"})


def create_app() -> FastAPI:
    log.setLevel(settings.log_level)
    if not log.handlers:
        stream = logging.StreamHandler()
        stream.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        log.addHandler(stream)
    log.propagate = False

    service = FastAPI(title="TaskFlow API")
    service.add_exception_handler(RecordMissing, report_missing)
    service.add_exception_handler(IntegrityError, report_conflict)
    service.add_exception_handler(SQLAlchemyError, report_unavailable)
    service.add_api_route(
        "/health",
        health,
        methods=["GET"],
        response_model=dict[str, str],
        responses={503: {"description": "Database unavailable"}},
    )
    service.include_router(catalog.router)
    service.include_router(work.router)
    return service


app = create_app()

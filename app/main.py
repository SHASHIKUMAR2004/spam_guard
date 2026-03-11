import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.api.routes_admin import router as admin_router
from app.api.routes_auth import router as auth_router
from app.api.routes_files import router as files_router
from app.api.routes_health import router as health_router
from app.api.routes_predict import router as predict_router
from app.api.routes_ui import router as ui_router
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging_config import setup_logging
from app.db.base import Base
from app.db.session import engine
from app.services.inference import inference_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    Base.metadata.create_all(bind=engine)
    inference_service.load()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.APP_DEBUG,
    lifespan=lifespan,
)

app.add_middleware(SessionMiddleware, secret_key="spam-guard-secret-key-2026")

register_exception_handlers(app)

app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start_time
    response.headers["X-Process-Time"] = f"{duration:.4f}"
    return response


@app.get("/ping")
def ping():
    return JSONResponse(content={"message": "pong"})


app.include_router(auth_router)
app.include_router(ui_router)
app.include_router(health_router)
app.include_router(predict_router)
app.include_router(files_router)
app.include_router(admin_router)
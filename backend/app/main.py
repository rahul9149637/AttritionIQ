"""FastAPI application entry point for AttritionIQ."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import logger, settings
from app.database.seed import init_db_and_seed
from app.routes import analytics, dataset, employees, health, model, predict, reports
from app.services.ml_service import ml_service


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Load ML artifacts and initialize/seed SQLite database on startup."""
    ml_service.load()
    init_db_and_seed()
    yield


app = FastAPI(
    title="AttritionIQ API",
    description="AI-Powered Employee Attrition Prediction System (ANN + FastAPI)",
    version=settings.MODEL_VERSION,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Centralized exception handler returning structured JSON errors."""
    logger.exception("Unhandled error on %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred."},
    )


app.include_router(health.router, prefix="/api")
app.include_router(predict.router, prefix="/api")
app.include_router(model.router, prefix="/api")
app.include_router(employees.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(dataset.router, prefix="/api")
app.include_router(reports.router, prefix="/api")

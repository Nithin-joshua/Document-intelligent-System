"""FastAPI application entry point."""

import os
from fastapi import FastAPI
from fastapi import Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db
from app.schema_bootstrap import ensure_database_schema_current

# Import models so SQLAlchemy can register their tables.
from app.models.document import Document
from app.models.document_type import DocumentType
from app.models.audit_log import AuditLog
from app.models.user import User


from app.routes.document_routes import router as document_router
from app.routes.document_type_routes import router as document_type_router
from app.routes.audit_log_routes import router as audit_log_router
from app.routes.auth_routes import router as auth_router
from app.middleware.rate_limit import RateLimitMiddleware

from contextlib import asynccontextmanager
from app.ai.engine_registry import pre_warm_engines_async

@asynccontextmanager
async def lifespan(app: FastAPI):
    await pre_warm_engines_async()
    yield

# Create base tables for fresh databases, then reconcile unstamped schemas with Alembic.
Base.metadata.create_all(bind=engine)
ensure_database_schema_current(engine)

app = FastAPI(
    title="AI Document Intelligence Platform API",
    description="Backend services for AI Document Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan
)

# Allow requests from the local frontend in browser and Docker setups.
frontend_port = os.getenv("FRONTEND_PORT", "3000")
origins = [
    f"http://localhost:{frontend_port}",
    f"http://127.0.0.1:{frontend_port}",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RateLimitMiddleware)


# Register API route groups.
app.include_router(auth_router)
app.include_router(document_router)
app.include_router(document_type_router)
app.include_router(audit_log_router)


@app.get("/")
def home():
    """Return a simple status message."""
    return {
        "message": "AI Document Intelligence Platform Backend Running"
    }


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Check API and database connectivity."""
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as exc:
        return {
            "status": "unhealthy",
            "database": f"disconnected: {str(exc)}"
        }

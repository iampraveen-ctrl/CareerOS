
from fastapi import FastAPI, HTTPException, status
from sqlalchemy import text

from app.database import engine, Base
from app.models.user import User
from app.models.job_application import JobApplication

from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.job_applications import router as job_applications_router


app = FastAPI(
    title="CareerOS API",
    version="1.0.0"
)


app.include_router(auth_router)
app.include_router(users_router)
app.include_router(job_applications_router)


Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {
        "message": "Welcome to CareerOS!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "CareerOS"
    }


@app.get("/db-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "status": "healthy"
        }

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed"
        )

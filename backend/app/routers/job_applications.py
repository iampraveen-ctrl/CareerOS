# ==============================
# JOB APPLICATION ROUTER
# ==============================

from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.job_application import JobApplication

from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationUpdate,
    JobApplicationResponse
)

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/job-applications",
    tags=["Job Applications"]
)


# ==============================
# CREATE JOB APPLICATION
# ==============================

@router.post(
    "/",
    response_model=JobApplicationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_job_application(
    job_data: JobApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    new_application = JobApplication(
        **job_data.model_dump(),
        user_id=current_user.id
    )

    db.add(new_application)

    db.commit()

    db.refresh(new_application)

    return new_application

# ==============================
# GET ALL JOB APPLICATIONS
# ==============================

@router.get(
    "/",
    response_model=list[JobApplicationResponse]
)
def get_job_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    applications = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id)
        .all()
    )

    return applications


# ==============================
# GET SINGLE JOB APPLICATION
# ==============================

@router.get(
    "/{application_id}",
    response_model=JobApplicationResponse
)
def get_job_application(
    application_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    application = (
        db.query(JobApplication)
        .filter(
            JobApplication.id == application_id,
            JobApplication.user_id == current_user.id
        )
        .first()
    )

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Job application not found"
        )

    return application

# ==============================
# UPDATE JOB APPLICATION
# ==============================

@router.patch(
    "/{application_id}",
    response_model=JobApplicationResponse
)
def update_job_application(
    application_id: int,
    job_data: JobApplicationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    application = (
        db.query(JobApplication)
        .filter(
            JobApplication.id == application_id,
            JobApplication.user_id == current_user.id
        )
        .first()
    )

    if application is None:
        raise HTTPException(
            status_code=404,
            detail="Job application not found"
        )

    update_data = job_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    for field, value in update_data.items():
        setattr(application, field, value)

    db.commit()
    db.refresh(application)

    return application
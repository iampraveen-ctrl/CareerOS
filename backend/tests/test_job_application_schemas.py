import pytest
from pydantic import ValidationError

from app.schemas.job_application import (
    JobApplicationCreate,
    JobApplicationUpdate
)


def test_valid_job_application():
    application = JobApplicationCreate(
        company_name="Google",
        job_title="Software Engineer",
        job_type="Full-time",
        location="Bangalore",
        salary="12 LPA",
        status="Wishlist"
    )

    assert application.company_name == "Google"
    assert application.job_type == "Full-time"
    assert application.status == "Wishlist"


def test_job_application_rejects_invalid_job_type():
    with pytest.raises(ValidationError):
        JobApplicationCreate(
            company_name="Google",
            job_title="Software Engineer",
            job_type="Permanent"
        )


def test_job_application_rejects_invalid_status():
    with pytest.raises(ValidationError):
        JobApplicationCreate(
            company_name="Google",
            job_title="Software Engineer",
            job_type="Full-time",
            status="Selected"
        )


def test_job_application_rejects_blank_company_name():
    with pytest.raises(ValidationError):
        JobApplicationCreate(
            company_name="   ",
            job_title="Software Engineer",
            job_type="Full-time"
        )


def test_job_application_rejects_missing_required_fields():
    with pytest.raises(ValidationError):
        JobApplicationCreate(
            company_name="Google",
            job_type="Full-time"
        )


def test_job_application_update_accepts_valid_status():
    application = JobApplicationUpdate(status="Interview")

    assert application.status == "Interview"


def test_job_application_update_rejects_invalid_status():
    with pytest.raises(ValidationError):
        JobApplicationUpdate(status="Selected")


def test_empty_job_application_update_is_allowed_by_schema():
    application = JobApplicationUpdate()

    assert application.model_dump(exclude_unset=True) == {}

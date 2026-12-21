
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict, field_validator


# Allowed job types
JobType = Literal[
    "Internship",
    "Full-time",
    "Part-time",
    "Contract",
    "Freelance"
]


# Allowed application statuses
JobStatus = Literal[
    "Wishlist",
    "Applied",
    "Assessment",
    "Interview",
    "Offer",
    "Rejected",
    "Withdrawn"
]


# ==============================
# JOB APPLICATION CREATE SCHEMA
# ==============================

class JobApplicationCreate(BaseModel):

    company_name: str = Field(
        min_length=2,
        max_length=150
    )

    job_title: str = Field(
        min_length=2,
        max_length=150
    )

    job_type: JobType

    location: str | None = Field(
        default=None,
        max_length=150
    )

    job_url: str | None = Field(
        default=None,
        max_length=500
    )

    salary: str | None = Field(
        default=None,
        max_length=100
    )

    status: JobStatus = "Wishlist"

    applied_date: date | None = None

    notes: str | None = None

    @field_validator("company_name", "job_title")
    @classmethod
    def validate_required_names(cls, value):
        value = value.strip()

        if len(value) < 2:
            raise ValueError("Must contain at least 2 characters")

        return value


# ==============================
# JOB APPLICATION UPDATE SCHEMA
# ==============================

class JobApplicationUpdate(BaseModel):

    company_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    job_title: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    job_type: JobType | None = None

    location: str | None = Field(
        default=None,
        max_length=150
    )

    job_url: str | None = Field(
        default=None,
        max_length=500
    )

    salary: str | None = Field(
        default=None,
        max_length=100
    )

    status: JobStatus | None = None

    applied_date: date | None = None

    notes: str | None = None


# ==============================
# JOB APPLICATION RESPONSE SCHEMA
# ==============================

class JobApplicationResponse(BaseModel):

    id: int
    user_id: int

    company_name: str
    job_title: str
    job_type: str

    location: str | None
    job_url: str | None
    salary: str | None

    status: str

    applied_date: date | None
    notes: str | None

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

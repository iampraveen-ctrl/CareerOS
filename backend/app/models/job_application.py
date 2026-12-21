
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    ForeignKey
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base


class JobApplication(Base):
    __tablename__ = "job_applications"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)

    # Foreign Key
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    # Job Information
    company_name = Column(String(150), nullable=False)

    job_title = Column(String(150), nullable=False)

    job_type = Column(String(30), nullable=False)

    location = Column(String(150), nullable=True)

    job_url = Column(String(500), nullable=True)

    salary = Column(String(100), nullable=True)

    # Application Tracking
    status = Column(
        String(20),
        default="Wishlist",
        nullable=False
    )

    applied_date = Column(Date, nullable=True)

    notes = Column(Text, nullable=True)

    # Timestamps
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Relationship
    user = relationship(
        "User",
        back_populates="job_applications"
    )

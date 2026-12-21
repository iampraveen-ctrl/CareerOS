
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )


class UserResponse(BaseModel):

    id: int

    full_name: str

    email: EmailStr

    is_active: bool

    created_at: datetime

    model_config = {
        "from_attributes": True
    }



# ==============================
# USER LOGIN SCHEMA
# ==============================

class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# ==============================
# JWT TOKEN RESPONSE SCHEMA
# ==============================

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"



# ==============================
# USER PROFILE UPDATE SCHEMA
# ==============================


class UserUpdate(BaseModel):

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value):
        if value is not None:
            value = value.strip()

            if len(value) < 2:
                raise ValueError("Full name must contain at least 2 characters")

        return value

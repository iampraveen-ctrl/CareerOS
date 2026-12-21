import pytest
from pydantic import ValidationError

from app.schemas.user import UserCreate, UserUpdate


def test_valid_user_registration():
    user = UserCreate(
        full_name="Praveen Kumar",
        email="praveen@example.com",
        password="StrongPass123"
    )

    assert user.full_name == "Praveen Kumar"
    assert user.email == "praveen@example.com"


def test_user_registration_rejects_short_name():
    with pytest.raises(ValidationError):
        UserCreate(
            full_name="A",
            email="praveen@example.com",
            password="StrongPass123"
        )


def test_user_registration_rejects_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            full_name="Praveen Kumar",
            email="invalid-email",
            password="StrongPass123"
        )


def test_user_registration_rejects_short_password():
    with pytest.raises(ValidationError):
        UserCreate(
            full_name="Praveen Kumar",
            email="praveen@example.com",
            password="short"
        )


def test_profile_update_trims_name():
    user = UserUpdate(full_name="  Praveen Kumar  ")

    assert user.full_name == "Praveen Kumar"


def test_profile_update_rejects_blank_name():
    with pytest.raises(ValidationError):
        UserUpdate(full_name="   ")

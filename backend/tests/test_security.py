from datetime import timedelta

from app.core import security


def test_password_hash_is_not_plain_text():
    hashed = security.hash_password("StrongPass123")

    assert hashed != "StrongPass123"
    assert hashed.startswith("scrypt$")


def test_password_verification_accepts_correct_password():
    hashed = security.hash_password("StrongPass123")

    assert security.verify_password("StrongPass123", hashed) is True


def test_password_verification_rejects_wrong_password():
    hashed = security.hash_password("StrongPass123")

    assert security.verify_password("WrongPass123", hashed) is False


def test_password_verification_rejects_invalid_hash():
    assert security.verify_password("StrongPass123", "invalid-hash") is False


def test_access_token_can_be_created_and_decoded(monkeypatch):
    monkeypatch.setattr(
        security,
        "JWT_SECRET_KEY",
        "career-os-test-secret-key-with-at-least-32-bytes"
    )

    token = security.create_access_token(
        data={"sub": "123"}
    )
    payload = security.decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "123"
    assert "exp" in payload
    assert "iat" in payload


def test_expired_access_token_is_rejected(monkeypatch):
    monkeypatch.setattr(
        security,
        "JWT_SECRET_KEY",
        "career-os-test-secret-key-with-at-least-32-bytes"
    )

    token = security.create_access_token(
        data={"sub": "123"},
        expires_delta=timedelta(seconds=-1)
    )

    assert security.decode_access_token(token) is None


def test_invalid_access_token_is_rejected(monkeypatch):
    monkeypatch.setattr(
        security,
        "JWT_SECRET_KEY",
        "career-os-test-secret-key-with-at-least-32-bytes"
    )

    assert security.decode_access_token("not-a-valid-token") is None
